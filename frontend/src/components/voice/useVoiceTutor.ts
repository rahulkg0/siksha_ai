"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import {
  askTeacher,
  ensureDemoSession,
  evaluateAnswer,
  getStoredToken,
  getWsBaseUrl,
  sendFollowUp,
  synthesizeSpeech,
  transcribeAudioBlob,
} from "@/lib/api";
import type {
  EvaluateAnswerResponse,
  FollowUpAction,
  LanguageCode,
  SpeechBeat,
  StudentProfile,
  TeachingResponse,
  VisualStep,
} from "@/lib/types";

export type TutorVoiceState =
  | "idle"
  | "listening"
  | "processing"
  | "generating"
  | "playing"
  | "speaking"
  | "waiting_for_response"
  | "error";

interface SpeechRecognitionAlternativeLike {
  transcript: string;
  confidence?: number;
}
interface SpeechRecognitionResultLike {
  isFinal: boolean;
  0: SpeechRecognitionAlternativeLike;
}
interface SpeechRecognitionEventLike {
  results: ArrayLike<SpeechRecognitionResultLike>;
}
interface SpeechRecognitionLike {
  lang: string;
  interimResults: boolean;
  continuous: boolean;
  onresult: ((ev: SpeechRecognitionEventLike) => void) | null;
  onerror: ((ev: { error: string }) => void) | null;
  onend: (() => void) | null;
  start: () => void;
  stop: () => void;
  abort: () => void;
}

const DISALLOWED_SCRIPT_REGEX = /[\u0370-\u03FF\u0400-\u04FF\u0590-\u05FF\u0600-\u06FF\u4E00-\u9FFF\u3040-\u30FF\uAC00-\uD7AF]/;
const UNCLEAR_MSG = "I couldn't understand that clearly. Please speak again.";

// ---------------------------------------------------------------------------
// AudioPlaybackManager
//
// Responsibilities:
//  • Maintains a SINGLE <audio> element for the entire lesson session.
//  • Queues audio segments by cue_id; plays them in order without gaps.
//  • Deduplicates in-flight TTS requests so the same step is never synthesised twice.
//  • Exposes cancel() to stop immediately (interrupt / barge-in).
//  • Never touches window.speechSynthesis when server audio is available.
// ---------------------------------------------------------------------------
interface AudioSegment {
  cueId: string;
  mimeType: string;
  audioBase64: string;
  onPlay: () => void;
  onEnd: () => void;
  onError: (err: string) => void;
}

class AudioPlaybackManager {
  private audio: HTMLAudioElement | null = null;
  private queue: AudioSegment[] = [];
  private cancelled = false;
  private playing = false;
  private inFlight = new Map<string, Promise<void>>();

  reset() {
    this.cancelled = false;
  }

  cancel() {
    this.cancelled = true;
    this.queue = [];
    this.playing = false;
    this.inFlight.clear();
    if (this.audio) {
      this.audio.pause();
      this.audio.src = "";
      this.audio = null;
    }
    console.debug("[AudioPlaybackManager] Cancelled and cleared queue.");
  }

  enqueue(segment: AudioSegment) {
    if (this.cancelled) return;
    this.queue.push(segment);
    if (!this.playing) {
      this._playNext();
    }
  }

  private _playNext() {
    if (this.cancelled || this.queue.length === 0) {
      this.playing = false;
      return;
    }
    this.playing = true;
    const seg = this.queue.shift()!;

    // Reuse existing audio element or create once
    if (!this.audio) {
      this.audio = new Audio();
    }
    const audio = this.audio;

    const dataUrl = `data:${seg.mimeType};base64,${seg.audioBase64}`;
    audio.src = dataUrl;
    audio.load();

    const cleanup = () => {
      audio.onended = null;
      audio.onerror = null;
    };

    audio.onended = () => {
      cleanup();
      console.debug("[AudioPlaybackManager] Segment ended: %s", seg.cueId);
      seg.onEnd();
      this._playNext();
    };

    audio.onerror = () => {
      cleanup();
      const err = `Audio element error for cue ${seg.cueId}`;
      console.warn("[AudioPlaybackManager]", err);
      seg.onError(err);
      this._playNext();
    };

    console.debug("[AudioPlaybackManager] Playing segment: %s", seg.cueId);
    seg.onPlay();
    audio.play().catch((err) => {
      console.warn("[AudioPlaybackManager] play() rejected for %s: %s", seg.cueId, err);
      cleanup();
      seg.onError(String(err));
      this._playNext();
    });
  }

  deduplicate(cueId: string, task: () => Promise<void>): Promise<void> {
    if (this.inFlight.has(cueId)) {
      return this.inFlight.get(cueId)!;
    }
    const p = task().finally(() => this.inFlight.delete(cueId));
    this.inFlight.set(cueId, p);
    return p;
  }

  get isPlaying() {
    return this.playing;
  }
}

// Browser speech fallback for when no server TTS is configured
function pickBestIndianVoice(lang: LanguageCode): SpeechSynthesisVoice | null {
  if (typeof window === "undefined" || !("speechSynthesis" in window)) return null;
  const voices = window.speechSynthesis.getVoices();
  if (!voices.length) return null;
  const targetPrefix = lang === "en" ? "en-IN" : "hi-IN";
  return (
    voices.find((v) => v.lang.toLowerCase() === targetPrefix.toLowerCase() && /lekha|rishi|google/i.test(v.name)) ||
    voices.find((v) => v.lang.toLowerCase().startsWith(lang === "en" ? "en-in" : "hi")) ||
    voices.find((v) => v.lang.toLowerCase().startsWith(lang === "en" ? "en" : "hi")) ||
    null
  );
}

// ---------------------------------------------------------------------------
// Hook
// ---------------------------------------------------------------------------
export function useVoiceTutor() {
  const [student, setStudent] = useState<StudentProfile | null>(null);
  const [voiceState, setVoiceState] = useState<TutorVoiceState>("idle");
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [lesson, setLesson] = useState<TeachingResponse | null>(null);
  const [evaluation, setEvaluation] = useState<EvaluateAnswerResponse | null>(null);
  const [activeStepIndex, setActiveStepIndex] = useState(0);
  const [isPlaying, setIsPlaying] = useState(false);
  const [liveTranscript, setLiveTranscript] = useState("");
  const [pendingTranscript, setPendingTranscript] = useState<string | null>(null);
  const [transcriptConfidence, setTranscriptConfidence] = useState<number | null>(null);
  const [activeSyncEvent, setActiveSyncEvent] = useState<string>("idle");
  const [micLevel, setMicLevel] = useState(0);
  const [speechRate, setSpeechRate] = useState(0.95);
  const [preferredLanguage, setPreferredLanguage] = useState<LanguageCode>("hinglish");

  const wsRef = useRef<WebSocket | null>(null);
  const playbackCancelledRef = useRef(false);
  const pausedBeatIndexRef = useRef(0);
  const stepTimerRef = useRef<number | null>(null);
  const recognitionRef = useRef<SpeechRecognitionLike | null>(null);
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const mediaStreamRef = useRef<MediaStream | null>(null);
  const audioCtxRef = useRef<AudioContext | null>(null);
  const rafLevelRef = useRef<number | null>(null);
  const silenceTimerRef = useRef<number | null>(null);
  const recordingStartMsRef = useRef<number>(0);
  const voiceStateRef = useRef<TutorVoiceState>("idle");
  voiceStateRef.current = voiceState;

  // Single shared playback manager — lives for the full component lifetime
  const apmRef = useRef<AudioPlaybackManager>(new AudioPlaybackManager());

  useEffect(() => {
    let active = true;
    ensureDemoSession()
      .then((profile) => {
        if (!active) return;
        setStudent(profile);
        setPreferredLanguage(profile.preferred_language);
      })
      .catch((err: Error) => {
        if (!active) return;
        setErrorMessage(err.message);
      });
    return () => {
      active = false;
    };
  }, []);

  const clearTimers = useCallback(() => {
    if (stepTimerRef.current !== null) {
      window.clearTimeout(stepTimerRef.current);
      stepTimerRef.current = null;
    }
    if (silenceTimerRef.current !== null) {
      window.clearTimeout(silenceTimerRef.current);
      silenceTimerRef.current = null;
    }
  }, []);

  const stopAudioPlayback = useCallback(
    (resetBeat = true) => {
      playbackCancelledRef.current = true;
      clearTimers();
      if (resetBeat) {
        pausedBeatIndexRef.current = 0;
      }
      // Cancel the playback manager — stops current audio and clears queue
      apmRef.current.cancel();
      // Also cancel any browser speechSynthesis in case it was used as final fallback
      if (typeof window !== "undefined" && "speechSynthesis" in window) {
        window.speechSynthesis.cancel();
      }
      setIsPlaying(false);
      setActiveSyncEvent("paused");
    },
    [clearTimers]
  );

  const stopMicResources = useCallback(() => {
    if (rafLevelRef.current !== null) {
      window.cancelAnimationFrame(rafLevelRef.current);
      rafLevelRef.current = null;
    }
    if (silenceTimerRef.current !== null) {
      window.clearTimeout(silenceTimerRef.current);
      silenceTimerRef.current = null;
    }
    if (recognitionRef.current) {
      try {
        recognitionRef.current.stop();
      } catch {
        // ignore
      }
      recognitionRef.current = null;
    }
    if (mediaStreamRef.current) {
      mediaStreamRef.current.getTracks().forEach((t) => t.stop());
      mediaStreamRef.current = null;
    }
    if (audioCtxRef.current) {
      audioCtxRef.current.close().catch(() => { });
      audioCtxRef.current = null;
    }
    setMicLevel(0);
  }, []);

  const interrupt = useCallback(() => {
    stopAudioPlayback(true);
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ type: "barge_in" }));
    }
    setVoiceState(lesson ? "waiting_for_response" : "idle");
  }, [lesson, stopAudioPlayback]);

  useEffect(() => {
    return () => {
      stopAudioPlayback(true);
      stopMicResources();
      if (wsRef.current) {
        wsRef.current.close();
      }
    };
  }, [stopAudioPlayback, stopMicResources]);

  // ---------------------------------------------------------------------------
  // speakSingleStep — now backed by AudioPlaybackManager
  // ---------------------------------------------------------------------------
  const speakSingleStep = useCallback(
    (step: VisualStep, lang: LanguageCode, rate: number): Promise<void> => {
      if (playbackCancelledRef.current) return Promise.resolve();
      setActiveSyncEvent(`scene_start:${step.cue_id}`);

      return apmRef.current.deduplicate(step.cue_id, () =>
        new Promise<void>(async (resolve) => {
          if (playbackCancelledRef.current) {
            resolve();
            return;
          }

          // ---- Performance timing ----
          const t0 = performance.now();
          let ttsResponse: Awaited<ReturnType<typeof synthesizeSpeech>> | null = null;

          try {
            setVoiceState("generating");
            ttsResponse = await synthesizeSpeech({
              text: step.narration_segment,
              language: lang,
              rate,
              cue_id: step.cue_id,
            });
            const ttsMs = Math.round(performance.now() - t0);
            console.info(
              "[TTS] Response received | cue=%s | provider=%s | use_browser=%s | audio_len=%d | latency=%dms",
              step.cue_id,
              ttsResponse.provider,
              ttsResponse.use_browser_tts,
              ttsResponse.audio_base64?.length ?? 0,
              ttsMs
            );
            if (ttsResponse.warning) {
              setErrorMessage(ttsResponse.warning);
            }
          } catch (err) {
            console.warn("[TTS] synthesizeSpeech failed for cue=%s, using browser speech fallback:", step.cue_id, err);
            setErrorMessage(
              err instanceof Error
                ? `${err.message} Playing with browser voice fallback.`
                : "Server voice synthesis unavailable. Playing with browser voice fallback."
            );
            ttsResponse = {
              provider: "browser_speech_synthesis",
              language: lang,
              bcp47_tag: lang === "en" ? "en-IN" : "hi-IN",
              rate,
              audio_base64: null,
              mime_type: null,
              use_browser_tts: true,
              clean_text: step.narration_segment,
              natural_text: step.narration_segment,
              cue_id: step.cue_id,
              voice_identity: "Browser SpeechSynthesis (en-IN / hi-IN)",
              beats: [{ text: step.narration_segment, pause_after_ms: 260 }],
            };
          }

          if (playbackCancelledRef.current) {
            resolve();
            return;
          }

          // ---- Server audio path (ElevenLabs / Sarvam / OpenAI) ----
          if (!ttsResponse.use_browser_tts && ttsResponse.audio_base64 && ttsResponse.mime_type) {
            console.info(
              "[TTS] Playback started: server audio | cue=%s | mime=%s",
              step.cue_id,
              ttsResponse.mime_type
            );
            apmRef.current.enqueue({
              cueId: step.cue_id,
              mimeType: ttsResponse.mime_type,
              audioBase64: ttsResponse.audio_base64,
              onPlay: () => {
                if (!playbackCancelledRef.current) {
                  setVoiceState("speaking");
                  setActiveSyncEvent(`audio_playing:${step.cue_id}`);
                }
              },
              onEnd: () => {
                console.info("[TTS] Audio ended | cue=%s", step.cue_id);
                setActiveSyncEvent(`scene_complete:${step.cue_id}`);
                resolve();
              },
              onError: (errMsg) => {
                console.warn("[TTS] Audio error | cue=%s | %s", step.cue_id, errMsg);
                setActiveSyncEvent(`scene_complete:${step.cue_id}`);
                resolve();
              },
            });
            return; // resolve() called by onEnd/onError above
          }

          // ---- Browser speechSynthesis fallback (only when use_browser_tts=true) ----
          // This path is ONLY reached when the backend explicitly returns use_browser_tts=true,
          // meaning no server TTS provider is configured. It is NOT a silent fallback.
          console.warn(
            "[TTS] Fallback activated: browser speechSynthesis | cue=%s | provider=%s",
            step.cue_id,
            ttsResponse.provider
          );

          const beats: SpeechBeat[] =
            ttsResponse.beats && ttsResponse.beats.length > 0
              ? ttsResponse.beats
              : ttsResponse.natural_text
                ? [{ text: ttsResponse.natural_text, pause_after_ms: 260 }]
                : [{ text: step.narration_segment, pause_after_ms: 260 }];

          const hasBrowserSpeech =
            typeof window !== "undefined" &&
            "speechSynthesis" in window &&
            typeof window.SpeechSynthesisUtterance !== "undefined";

          if (!hasBrowserSpeech) {
            setActiveSyncEvent(`scene_complete:${step.cue_id}`);
            resolve();
            return;
          }

          setVoiceState("speaking");
          window.speechSynthesis.cancel();

          // Play beats sequentially — each utterance resolves before the next starts
          const playBeat = (idx: number): Promise<void> =>
            new Promise((res) => {
              if (playbackCancelledRef.current || idx >= beats.length) {
                res();
                return;
              }
              const beat = beats[idx];
              const utter = new window.SpeechSynthesisUtterance(beat.text);
              const matchedVoice = pickBestIndianVoice(lang);
              if (matchedVoice) utter.voice = matchedVoice;
              utter.lang = lang === "en" ? "en-IN" : "hi-IN";
              utter.rate = rate;
              utter.pitch = 1.04;

              const safetyMs = Math.max(1800, Math.round((beat.text.split(/\s+/).length * 420) / Math.max(0.7, rate)) + 800);
              const safetyTimer = window.setTimeout(res, safetyMs);

              utter.onend = () => {
                window.clearTimeout(safetyTimer);
                if (beat.pause_after_ms > 0 && !playbackCancelledRef.current) {
                  window.setTimeout(res, beat.pause_after_ms);
                } else {
                  res();
                }
              };
              utter.onerror = () => {
                window.clearTimeout(safetyTimer);
                res();
              };
              window.speechSynthesis.speak(utter);
            });

          for (let i = 0; i < beats.length; i++) {
            if (playbackCancelledRef.current) break;
            pausedBeatIndexRef.current = i;
            setActiveSyncEvent(`audio_beat:${step.cue_id}:${i + 1}/${beats.length}`);
            await playBeat(i);
          }
          pausedBeatIndexRef.current = 0;
          setActiveSyncEvent(`scene_complete:${step.cue_id}`);
          resolve();
        })
      );
    },
    [] // No deps — uses refs only to avoid stale closures
  );

  // ---------------------------------------------------------------------------
  // playLessonFromStep — drives the step loop
  // ---------------------------------------------------------------------------
  const playLessonFromStep = useCallback(
    async (
      targetLesson: TeachingResponse,
      startIndex = 0,
      rateOverride?: number,
      singleStepOnly = false,
      _startBeatIndex = 0
    ) => {
      // Cancel previous session, then reset for new one
      stopAudioPlayback(_startBeatIndex === 0);
      playbackCancelledRef.current = false;
      apmRef.current.reset();
      setIsPlaying(true);
      setVoiceState("playing");

      const rateToUse = rateOverride ?? speechRate;
      const steps = targetLesson.visual_plan.steps;
      const endIndex = singleStepOnly ? Math.min(steps.length, startIndex + 1) : steps.length;

      for (let i = startIndex; i < endIndex; i++) {
        if (playbackCancelledRef.current) break;
        setActiveStepIndex(i);
        await speakSingleStep(steps[i], targetLesson.detected_language, rateToUse);
      }

      if (!playbackCancelledRef.current) {
        setIsPlaying(false);
        pausedBeatIndexRef.current = 0;
        setVoiceState("waiting_for_response");
      }
    },
    [speechRate, speakSingleStep, stopAudioPlayback]
  );

  const ensureWs = useCallback((): WebSocket | null => {
    if (typeof window === "undefined") return null;
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      return wsRef.current;
    }
    const token = getStoredToken();
    if (!token) return null;
    try {
      const ws = new WebSocket(`${getWsBaseUrl()}/api/v1/ws/tutor?token=${encodeURIComponent(token)}`);
      wsRef.current = ws;
      return ws;
    } catch {
      return null;
    }
  }, []);

  const submitQuestion = useCallback(
    async (questionText: string, subjectHint?: string, langOverride?: LanguageCode) => {
      const trimmed = questionText.trim();
      if (!trimmed) return;
      if (DISALLOWED_SCRIPT_REGEX.test(trimmed)) {
        setErrorMessage(UNCLEAR_MSG);
        setVoiceState("error");
        return;
      }

      stopAudioPlayback(true);
      setErrorMessage(null);
      setPendingTranscript(null);
      setEvaluation(null);
      setVoiceState("processing");
      setLiveTranscript(trimmed);

      try {
        const profile = student ?? (await ensureDemoSession());
        if (!student) setStudent(profile);
        ensureWs();

        setVoiceState("generating");
        const t0 = performance.now();
        const res = await askTeacher({
          question: trimmed,
          class_level: (profile.class_level as 6 | 7 | 8) || 7,
          subject: subjectHint,
          preferred_language: langOverride ?? preferredLanguage,
          session_id: lesson?.session_id,
        });
        console.info("[AI] Teaching response received in %.0fms", performance.now() - t0);

        setLesson(res);
        setActiveStepIndex(0);
        await playLessonFromStep(res, 0);
      } catch (err) {
        setErrorMessage(err instanceof Error ? err.message : "Could not reach Shiksha AI teacher.");
        setVoiceState("error");
      }
    },
    [ensureWs, lesson?.session_id, playLessonFromStep, preferredLanguage, stopAudioPlayback, student]
  );

  const triggerFollowUp = useCallback(
    async (action: FollowUpAction, langOverride?: LanguageCode) => {
      if (!lesson) return;
      stopAudioPlayback(true);
      setErrorMessage(null);
      setVoiceState("generating");

      try {
        const targetLang = langOverride ?? (action === "hindi" ? "hi" : preferredLanguage);
        const res = await sendFollowUp({
          session_id: lesson.session_id,
          action,
          topic_slug: lesson.topic_slug,
          preferred_language: targetLang,
        });
        setLesson(res);
        setActiveStepIndex(0);
        await playLessonFromStep(res, 0);
      } catch (err) {
        setErrorMessage(err instanceof Error ? err.message : "Follow-up failed.");
        setVoiceState("error");
      }
    },
    [lesson, playLessonFromStep, preferredLanguage, stopAudioPlayback]
  );

  const changeLessonLanguage = useCallback(
    async (nextLang: LanguageCode) => {
      setPreferredLanguage(nextLang);
      if (lesson) {
        await triggerFollowUp("step_by_step", nextLang);
      }
    },
    [lesson, triggerFollowUp]
  );

  const toggleSlowDown = useCallback(() => {
    const nextRate = speechRate <= 0.8 ? 0.95 : speechRate < 1.0 ? 1.1 : 0.75;
    setSpeechRate(nextRate);
    if (lesson && isPlaying) {
      playLessonFromStep(lesson, activeStepIndex, nextRate, false, pausedBeatIndexRef.current);
    }
  }, [activeStepIndex, isPlaying, lesson, playLessonFromStep, speechRate]);

  const submitStudentAnswer = useCallback(
    async (answerText: string) => {
      if (!lesson || !answerText.trim()) return;
      stopAudioPlayback(true);
      setErrorMessage(null);
      setVoiceState("processing");

      try {
        const evalRes = await evaluateAnswer({
          session_id: lesson.session_id,
          question_asked: lesson.check_question,
          student_answer: answerText.trim(),
          topic_slug: lesson.topic_slug,
          expected_concepts: lesson.expected_concepts,
          preferred_language: lesson.detected_language,
        });
        setEvaluation(evalRes);
        if (evalRes.alternate_visual_plan) {
          setLesson((prev) =>
            prev ? { ...prev, visual_plan: evalRes.alternate_visual_plan! } : prev
          );
          setActiveStepIndex(0);
        }
        setVoiceState("waiting_for_response");
      } catch (err) {
        setErrorMessage(err instanceof Error ? err.message : "Could not evaluate answer.");
        setVoiceState("error");
      }
    },
    [lesson, stopAudioPlayback]
  );

  const handleBackendBlobTranscription = useCallback(
    async (
      chunks: BlobPart[],
      mimeType: string,
      onTranscriptReady: (text: string) => void
    ) => {
      const durationMs = Date.now() - recordingStartMsRef.current;
      stopMicResources();
      if (chunks.length === 0 || durationMs < 400) {
        setErrorMessage(UNCLEAR_MSG);
        setVoiceState("error");
        return;
      }

      const blob = new Blob(chunks, { type: mimeType || "audio/webm" });
      setVoiceState("processing");
      try {
        const stt = await transcribeAudioBlob(blob, preferredLanguage);
        const reliable = stt.is_reliable !== false;
        const cleanText = (stt.transcript || "").trim();
        setTranscriptConfidence(typeof stt.confidence === "number" ? stt.confidence : null);

        console.info(
          "[STT] Transcription result | provider=%s | reliable=%s | confidence=%.2f | text='%.60s'",
          stt.provider,
          reliable,
          stt.confidence ?? 0,
          cleanText
        );

        if (!reliable || !cleanText || DISALLOWED_SCRIPT_REGEX.test(cleanText)) {
          setErrorMessage(stt.rejection_reason || UNCLEAR_MSG);
          setPendingTranscript("");
          setVoiceState("error");
          return;
        }

        setLiveTranscript(cleanText);
        if (typeof stt.confidence === "number" && stt.confidence < 0.72) {
          setPendingTranscript(cleanText);
          setVoiceState("waiting_for_response");
          return;
        }
        onTranscriptReady(cleanText);
      } catch {
        setErrorMessage("Audio transcription failed. Please type your question below.");
        setVoiceState("error");
      }
    },
    [preferredLanguage, stopMicResources]
  );

  const startVoiceCapture = useCallback(
    async (onTranscriptReady: (text: string) => void) => {
      if (voiceStateRef.current === "speaking" || voiceStateRef.current === "playing") {
        interrupt();
      }
      setErrorMessage(null);
      setPendingTranscript(null);
      setTranscriptConfidence(null);
      setLiveTranscript("");
      recordingStartMsRef.current = Date.now();
      setVoiceState("listening");

      if (navigator.mediaDevices?.getUserMedia) {
        try {
          const stream = await navigator.mediaDevices.getUserMedia({
            audio: {
              echoCancellation: true,
              noiseSuppression: true,
              autoGainControl: true,
              channelCount: 1,
              sampleRate: 16000,
            },
          });
          mediaStreamRef.current = stream;

          const AudioCtx =
            window.AudioContext ||
            (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext;
          if (AudioCtx) {
            const ctx = new AudioCtx();
            audioCtxRef.current = ctx;
            const source = ctx.createMediaStreamSource(stream);
            const analyser = ctx.createAnalyser();
            analyser.fftSize = 256;
            source.connect(analyser);
            const data = new Uint8Array(analyser.frequencyBinCount);

            const tick = () => {
              analyser.getByteFrequencyData(data);
              const avg = data.reduce((a, b) => a + b, 0) / data.length;
              setMicLevel(Math.min(100, Math.round((avg / 128) * 100)));
              rafLevelRef.current = window.requestAnimationFrame(tick);
            };
            rafLevelRef.current = window.requestAnimationFrame(tick);
          }
        } catch {
          stopMicResources();
          setErrorMessage("Microphone permission denied or unavailable. You can type your question below.");
          setVoiceState("error");
          return;
        }
      }

      const SpeechRecCtor =
        (window as unknown as { SpeechRecognition?: new () => SpeechRecognitionLike }).SpeechRecognition ||
        (window as unknown as { webkitSpeechRecognition?: new () => SpeechRecognitionLike }).webkitSpeechRecognition;

      if (SpeechRecCtor) {
        const rec = new SpeechRecCtor();
        recognitionRef.current = rec;
        rec.lang = preferredLanguage === "en" ? "en-IN" : "hi-IN";
        rec.interimResults = true;
        rec.continuous = true;

        let latestText = "";
        let latestConf = 1.0;
        let handledFallback = false;

        silenceTimerRef.current = window.setTimeout(() => {
          try { rec.stop(); } catch { /* ignore */ }
        }, 8000);

        const resetSilenceTimeout = () => {
          if (silenceTimerRef.current !== null) {
            window.clearTimeout(silenceTimerRef.current);
          }
          silenceTimerRef.current = window.setTimeout(() => {
            try { rec.stop(); } catch { /* ignore */ }
          }, 1800);
        };

        rec.onresult = (ev) => {
          let combined = "";
          let confSum = 0;
          let confCount = 0;
          for (let i = 0; i < ev.results.length; i++) {
            const alt = ev.results[i][0];
            combined += alt.transcript + " ";
            if (typeof alt.confidence === "number" && alt.confidence > 0) {
              confSum += alt.confidence;
              confCount += 1;
            }
          }
          latestText = combined.trim();
          latestConf = confCount > 0 ? confSum / confCount : 0.85;
          setLiveTranscript(latestText);
          if (latestText) {
            resetSilenceTimeout();
          }
        };

        rec.onerror = (ev) => {
          if (ev.error === "aborted") {
            stopMicResources();
            setVoiceState(lesson ? "waiting_for_response" : "idle");
            return;
          }
          if (ev.error === "no-speech") {
            stopMicResources();
            setErrorMessage(UNCLEAR_MSG);
            setVoiceState("error");
            return;
          }
          if (
            (ev.error === "network" || ev.error === "service-not-allowed") &&
            mediaStreamRef.current &&
            typeof MediaRecorder !== "undefined"
          ) {
            handledFallback = true;
            recognitionRef.current = null;
            if (silenceTimerRef.current !== null) {
              window.clearTimeout(silenceTimerRef.current);
              silenceTimerRef.current = null;
            }
            const recorder = new MediaRecorder(mediaStreamRef.current);
            mediaRecorderRef.current = recorder;
            recordingStartMsRef.current = Date.now();
            const chunks: BlobPart[] = [];
            recorder.ondataavailable = (e) => {
              if (e.data.size > 0) chunks.push(e.data);
            };
            recorder.onstop = () => {
              mediaRecorderRef.current = null;
              handleBackendBlobTranscription(chunks, recorder.mimeType || "audio/webm", onTranscriptReady);
            };
            recorder.start(250);
            silenceTimerRef.current = window.setTimeout(() => {
              if (recorder.state === "recording") recorder.stop();
            }, 5500);
            return;
          }

          stopMicResources();
          setErrorMessage(UNCLEAR_MSG);
          setVoiceState("error");
        };

        rec.onend = () => {
          if (handledFallback) return;
          stopMicResources();
          if (latestText) {
            if (DISALLOWED_SCRIPT_REGEX.test(latestText) || latestConf < 0.35) {
              setErrorMessage(UNCLEAR_MSG);
              setPendingTranscript("");
              setVoiceState("error");
              return;
            }
            setTranscriptConfidence(Math.round(latestConf * 100) / 100);
            setVoiceState("processing");
            onTranscriptReady(latestText);
          } else if (voiceStateRef.current === "listening") {
            setVoiceState(lesson ? "waiting_for_response" : "idle");
          }
        };

        rec.start();
        return;
      }

      if (mediaStreamRef.current && typeof MediaRecorder !== "undefined") {
        const recorder = new MediaRecorder(mediaStreamRef.current);
        mediaRecorderRef.current = recorder;
        recordingStartMsRef.current = Date.now();
        const chunks: BlobPart[] = [];
        recorder.ondataavailable = (e) => {
          if (e.data.size > 0) chunks.push(e.data);
        };
        recorder.onstop = () => {
          mediaRecorderRef.current = null;
          handleBackendBlobTranscription(chunks, recorder.mimeType || "audio/webm", onTranscriptReady);
        };
        recorder.start(250);
        silenceTimerRef.current = window.setTimeout(() => {
          if (recorder.state === "recording") recorder.stop();
        }, 5500);
        return;
      }

      stopMicResources();
      setErrorMessage("Microphone input is not supported in this browser. Use the text box below.");
      setVoiceState("error");
    },
    [handleBackendBlobTranscription, interrupt, lesson, preferredLanguage, stopMicResources]
  );

  const stopVoiceCapture = useCallback(() => {
    if (mediaRecorderRef.current && mediaRecorderRef.current.state === "recording") {
      mediaRecorderRef.current.stop();
      return;
    }
    stopMicResources();
    if (voiceStateRef.current === "listening") {
      setVoiceState(lesson ? "waiting_for_response" : "idle");
    }
  }, [lesson, stopMicResources]);

  const togglePlayPause = useCallback(() => {
    if (!lesson) return;
    if (isPlaying) {
      stopAudioPlayback(false);
      setVoiceState("waiting_for_response");
    } else {
      playLessonFromStep(lesson, activeStepIndex, speechRate, false, pausedBeatIndexRef.current);
    }
  }, [activeStepIndex, isPlaying, lesson, playLessonFromStep, speechRate, stopAudioPlayback]);

  const replayLesson = useCallback(() => {
    if (!lesson) return;
    playLessonFromStep(lesson, 0, speechRate, false, 0);
  }, [lesson, playLessonFromStep, speechRate]);

  const replayCurrentStep = useCallback(() => {
    if (!lesson) return;
    playLessonFromStep(lesson, activeStepIndex, speechRate, true, 0);
  }, [activeStepIndex, lesson, playLessonFromStep, speechRate]);

  const nextStep = useCallback(() => {
    if (!lesson) return;
    const nextIdx = Math.min(lesson.visual_plan.steps.length - 1, activeStepIndex + 1);
    if (isPlaying) {
      playLessonFromStep(lesson, nextIdx, speechRate, false, 0);
    } else {
      pausedBeatIndexRef.current = 0;
      setActiveStepIndex(nextIdx);
    }
  }, [activeStepIndex, isPlaying, lesson, playLessonFromStep, speechRate]);

  const selectStep = useCallback(
    (idx: number) => {
      if (!lesson) return;
      if (isPlaying) {
        playLessonFromStep(lesson, idx, speechRate, false, 0);
      } else {
        pausedBeatIndexRef.current = 0;
        setActiveStepIndex(idx);
      }
    },
    [isPlaying, lesson, playLessonFromStep, speechRate]
  );

  const dismissPendingTranscript = useCallback(() => {
    setPendingTranscript(null);
    setErrorMessage(null);
    setVoiceState(lesson ? "waiting_for_response" : "idle");
  }, [lesson]);

  return {
    student,
    voiceState,
    errorMessage,
    lesson,
    evaluation,
    activeStepIndex,
    isPlaying,
    liveTranscript,
    pendingTranscript,
    transcriptConfidence,
    activeSyncEvent,
    micLevel,
    speechRate,
    preferredLanguage,
    setPreferredLanguage,
    setSpeechRate,
    changeLessonLanguage,
    toggleSlowDown,
    submitQuestion,
    triggerFollowUp,
    submitStudentAnswer,
    startVoiceCapture,
    stopVoiceCapture,
    interrupt,
    togglePlayPause,
    replayLesson,
    replayCurrentStep,
    nextStep,
    selectStep,
    dismissPendingTranscript,
  };
}
