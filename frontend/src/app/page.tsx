"use client";

import React, { useCallback, useEffect, useRef, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { AnimatePresence, motion } from "framer-motion";
import {
  ArrowRight,
  Keyboard,
  Loader2,
  Mic,
  MicOff,
  Volume2,
} from "lucide-react";
import { ensureDemoSession, transcribeAudioBlob } from "@/lib/api";
import type { LanguageCode, StudentProfile } from "@/lib/types";

type HomeVoiceState = "ready" | "listening" | "processing" | "speaking" | "error";

interface SpeechRecognitionAlternativeLike {
  transcript: string;
}
interface SpeechRecognitionResultLike {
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
}

const WAVE_BARS = [
  { scale: 0.34, color: "#2563EB" },
  { scale: 0.68, color: "#4F46E5" },
  { scale: 0.46, color: "#783CEB" },
  { scale: 0.94, color: "#783CEB" },
  { scale: 0.72, color: "#A855F7" },
  { scale: 1.0, color: "#D946A8" },
  { scale: 0.68, color: "#D946A8" },
  { scale: 0.88, color: "#EC4899" },
  { scale: 0.52, color: "#FF786B" },
  { scale: 0.7, color: "#FF786B" },
  { scale: 0.38, color: "#2563EB" },
];

const POPULAR_TOPICS = [
  {
    title: "Photosynthesis",
    subject: "Science",
    query: "Explain photosynthesis in Hindi",
    accent: "group-hover:border-[#783CEB]/60",
    illustration: (
      <svg viewBox="0 0 44 44" className="h-10 w-10 shrink-0" aria-hidden="true">
        <defs>
          <linearGradient id="illu-photo" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stopColor="#142D70" />
            <stop offset="100%" stopColor="#783CEB" />
          </linearGradient>
        </defs>
        <rect width="44" height="44" rx="10" fill="url(#illu-photo)" />
        <circle cx="14" cy="13" r="4.5" fill="#FF786B" />
        <path d="M22 35V18" stroke="#FFFFFF" strokeWidth="2" strokeLinecap="round" />
        <path d="M22 23 C28 17, 35 19, 34 24 C33 28, 27 29, 22 26 Z" fill="#34D399" />
        <path d="M22 27 C16 21, 11 23, 12 27.5 C13 31, 18 31.5, 22 29.5 Z" fill="#6EE7B7" />
      </svg>
    ),
  },
  {
    title: "Water Cycle",
    subject: "Science",
    query: "Explain the water cycle step by step",
    accent: "group-hover:border-[#2563EB]/60",
    illustration: (
      <svg viewBox="0 0 44 44" className="h-10 w-10 shrink-0" aria-hidden="true">
        <defs>
          <linearGradient id="illu-water" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stopColor="#142D70" />
            <stop offset="100%" stopColor="#2563EB" />
          </linearGradient>
        </defs>
        <rect width="44" height="44" rx="10" fill="url(#illu-water)" />
        <ellipse cx="22" cy="16" rx="10" ry="5" fill="#FFFFFF" opacity="0.95" />
        <line x1="17" y1="24" x2="15" y2="29" stroke="#93C5FD" strokeWidth="2" strokeLinecap="round" />
        <line x1="23" y1="24" x2="21" y2="29" stroke="#93C5FD" strokeWidth="2" strokeLinecap="round" />
        <line x1="29" y1="24" x2="27" y2="29" stroke="#93C5FD" strokeWidth="2" strokeLinecap="round" />
        <path d="M9 34 H35" stroke="#FF786B" strokeWidth="2.2" strokeLinecap="round" />
      </svg>
    ),
  },
  {
    title: "Fractions",
    subject: "Mathematics",
    query: "Explain fractions and numerator denominator",
    accent: "group-hover:border-[#D946A8]/60",
    illustration: (
      <svg viewBox="0 0 44 44" className="h-10 w-10 shrink-0" aria-hidden="true">
        <defs>
          <linearGradient id="illu-frac" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stopColor="#783CEB" />
            <stop offset="100%" stopColor="#D946A8" />
          </linearGradient>
        </defs>
        <rect width="44" height="44" rx="10" fill="url(#illu-frac)" />
        <rect x="7" y="16" width="8.5" height="12" rx="2" fill="#FFFFFF" />
        <rect x="17.7" y="16" width="8.5" height="12" rx="2" fill="#FFFFFF" />
        <rect x="28.5" y="16" width="8.5" height="12" rx="2" fill="rgba(255,255,255,0.22)" stroke="#FFFFFF" strokeWidth="1.2" />
      </svg>
    ),
  },
  {
    title: "Solar System",
    subject: "Social Science",
    query: "Show the solar system in 3D",
    accent: "group-hover:border-[#FF786B]/60",
    illustration: (
      <svg viewBox="0 0 44 44" className="h-10 w-10 shrink-0" aria-hidden="true">
        <defs>
          <linearGradient id="illu-solar" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stopColor="#080B1A" />
            <stop offset="100%" stopColor="#142D70" />
          </linearGradient>
        </defs>
        <rect width="44" height="44" rx="10" fill="url(#illu-solar)" />
        <circle cx="22" cy="22" r="5.5" fill="#FF786B" />
        <ellipse cx="22" cy="22" rx="15" ry="8.5" fill="none" stroke="#C2C5DA" strokeOpacity="0.6" strokeWidth="1.3" />
        <circle cx="35" cy="22" r="2.8" fill="#60A5FA" />
      </svg>
    ),
  },
];

export default function HomePage() {
  const router = useRouter();
  const [voiceState, setVoiceState] = useState<HomeVoiceState>("ready");
  const [liveTranscript, setLiveTranscript] = useState("");
  const [micLevel, setMicLevel] = useState(0);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [showTextInput, setShowTextInput] = useState(false);
  const [typedQuestion, setTypedQuestion] = useState("");
  const [preferredLanguage, setPreferredLanguage] = useState<LanguageCode>("hinglish");

  const recognitionRef = useRef<SpeechRecognitionLike | null>(null);
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const mediaStreamRef = useRef<MediaStream | null>(null);
  const audioCtxRef = useRef<AudioContext | null>(null);
  const rafRef = useRef<number | null>(null);
  const silenceTimerRef = useRef<number | null>(null);
  const textInputRef = useRef<HTMLInputElement | null>(null);
  const stateRef = useRef<HomeVoiceState>("ready");
  stateRef.current = voiceState;

  useEffect(() => {
    ensureDemoSession()
      .then((profile) => setPreferredLanguage(profile.preferred_language))
      .catch(() => {});

    const onPrefsUpdated = (ev: Event) => {
      const detail = (ev as CustomEvent<StudentProfile>).detail;
      if (detail?.preferred_language) {
        setPreferredLanguage(detail.preferred_language);
      }
    };
    window.addEventListener("shiksha:preferences-updated", onPrefsUpdated);
    return () => window.removeEventListener("shiksha:preferences-updated", onPrefsUpdated);
  }, []);

  const stopMicResources = useCallback(() => {
    if (rafRef.current !== null) {
      window.cancelAnimationFrame(rafRef.current);
      rafRef.current = null;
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
    if (mediaRecorderRef.current && mediaRecorderRef.current.state !== "inactive") {
      try {
        mediaRecorderRef.current.stop();
      } catch {
        // ignore
      }
    }
    mediaRecorderRef.current = null;
    if (mediaStreamRef.current) {
      mediaStreamRef.current.getTracks().forEach((t) => t.stop());
      mediaStreamRef.current = null;
    }
    if (audioCtxRef.current) {
      audioCtxRef.current.close().catch(() => {});
      audioCtxRef.current = null;
    }
    setMicLevel(0);
  }, []);

  useEffect(() => {
    return () => stopMicResources();
  }, [stopMicResources]);

  const launchClassroomWithQuestion = useCallback(
    async (question: string) => {
      const cleaned = question.trim();
      if (!cleaned) return;
      setVoiceState("processing");
      setErrorMessage(null);
      try {
        await ensureDemoSession();
      } catch {
        // classroom also initializes session
      }
      setVoiceState("speaking");
      await new Promise((r) => window.setTimeout(r, 360));
      router.push(`/classroom?q=${encodeURIComponent(cleaned)}`);
    },
    [router]
  );

  const startMediaRecorderFallback = useCallback(
    (stream: MediaStream) => {
      if (typeof MediaRecorder === "undefined") {
        stopMicResources();
        setErrorMessage("Live speech recognition is unavailable in this browser. Type your question below.");
        setShowTextInput(true);
        setVoiceState("error");
        return;
      }

      const recorder = new MediaRecorder(stream);
      mediaRecorderRef.current = recorder;
      const chunks: BlobPart[] = [];
      recorder.ondataavailable = (e) => {
        if (e.data.size > 0) chunks.push(e.data);
      };
      recorder.onstop = async () => {
        mediaRecorderRef.current = null;
        stopMicResources();
        if (chunks.length === 0) {
          setVoiceState("ready");
          return;
        }
        setVoiceState("processing");
        const blob = new Blob(chunks, { type: recorder.mimeType || "audio/webm" });
        try {
          await ensureDemoSession();
          const stt = await transcribeAudioBlob(blob, preferredLanguage);
          if (stt.transcript) {
            setLiveTranscript(stt.transcript);
            await launchClassroomWithQuestion(stt.transcript);
          } else {
            setErrorMessage(
              "Didn’t catch clear words — tap the mic and speak closer, or type your question below."
            );
            setShowTextInput(true);
            setVoiceState("error");
            window.setTimeout(() => textInputRef.current?.focus(), 100);
          }
        } catch {
          setErrorMessage("Unable to transcribe audio right now. Please type your question below.");
          setShowTextInput(true);
          setVoiceState("error");
          window.setTimeout(() => textInputRef.current?.focus(), 100);
        }
      };
      recorder.start(250);
      silenceTimerRef.current = window.setTimeout(() => {
        if (recorder.state === "recording") recorder.stop();
      }, 5500);
    },
    [launchClassroomWithQuestion, preferredLanguage, stopMicResources]
  );

  const handleTapToSpeak = useCallback(async () => {
    if (voiceState === "listening") {
      if (mediaRecorderRef.current && mediaRecorderRef.current.state === "recording") {
        mediaRecorderRef.current.stop();
        return;
      }
      stopMicResources();
      if (liveTranscript.trim()) {
        await launchClassroomWithQuestion(liveTranscript);
      } else {
        setVoiceState("ready");
      }
      return;
    }

    setErrorMessage(null);
    setLiveTranscript("");
    setVoiceState("listening");

    let activeStream: MediaStream | null = null;
    if (navigator.mediaDevices?.getUserMedia) {
      try {
        const stream = await navigator.mediaDevices.getUserMedia({
          audio: {
            echoCancellation: true,
            noiseSuppression: true,
            autoGainControl: true,
          },
        });
        mediaStreamRef.current = stream;
        activeStream = stream;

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
            rafRef.current = window.requestAnimationFrame(tick);
          };
          rafRef.current = window.requestAnimationFrame(tick);
        }
      } catch {
        stopMicResources();
        setErrorMessage(
          "Microphone permission denied or no mic found. Allow mic access or type your question below."
        );
        setShowTextInput(true);
        setVoiceState("error");
        window.setTimeout(() => textInputRef.current?.focus(), 100);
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
      let handledFallback = false;

      silenceTimerRef.current = window.setTimeout(() => {
        try {
          rec.stop();
        } catch {
          // ignore
        }
      }, 8000);

      const resetTrailingSilence = () => {
        if (silenceTimerRef.current !== null) {
          window.clearTimeout(silenceTimerRef.current);
        }
        silenceTimerRef.current = window.setTimeout(() => {
          try {
            rec.stop();
          } catch {
            // ignore
          }
        }, 1800);
      };

      rec.onresult = (ev) => {
        let combined = "";
        for (let i = 0; i < ev.results.length; i++) {
          combined += ev.results[i][0].transcript + " ";
        }
        latestText = combined.trim();
        setLiveTranscript(latestText);
        if (latestText) {
          resetTrailingSilence();
        }
      };

      rec.onerror = (ev) => {
        if (ev.error === "aborted") {
          stopMicResources();
          setVoiceState("ready");
          return;
        }
        if (ev.error === "no-speech") {
          stopMicResources();
          setErrorMessage("Didn’t catch any words — tap the mic and speak, or type below.");
          setShowTextInput(true);
          setVoiceState("error");
          return;
        }
        if ((ev.error === "network" || ev.error === "service-not-allowed") && activeStream) {
          handledFallback = true;
          recognitionRef.current = null;
          if (silenceTimerRef.current !== null) {
            window.clearTimeout(silenceTimerRef.current);
            silenceTimerRef.current = null;
          }
          startMediaRecorderFallback(activeStream);
          return;
        }

        stopMicResources();
        setErrorMessage(
          ev.error === "not-allowed"
            ? "Microphone permission was blocked. Allow mic access or type below."
            : "Voice capture encountered an issue. Please type your question below."
        );
        setShowTextInput(true);
        setVoiceState("error");
        window.setTimeout(() => textInputRef.current?.focus(), 100);
      };

      rec.onend = () => {
        if (handledFallback) return;
        stopMicResources();
        if (latestText) {
          launchClassroomWithQuestion(latestText);
        } else if (stateRef.current === "listening") {
          setVoiceState("ready");
        }
      };

      try {
        rec.start();
      } catch {
        stopMicResources();
        setErrorMessage("Could not start speech recognition. Type your question below.");
        setShowTextInput(true);
        setVoiceState("error");
      }
      return;
    }

    if (activeStream) {
      startMediaRecorderFallback(activeStream);
      return;
    }

    stopMicResources();
    setErrorMessage("Speech recognition is not supported in this browser. Type your question below.");
    setShowTextInput(true);
    setVoiceState("error");
  }, [
    launchClassroomWithQuestion,
    liveTranscript,
    preferredLanguage,
    startMediaRecorderFallback,
    stopMicResources,
    voiceState,
  ]);

  const handleTypedSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!typedQuestion.trim()) return;
    await launchClassroomWithQuestion(typedQuestion);
  };

  const statusHeadline =
    voiceState === "listening"
      ? "Listening to you…"
      : voiceState === "processing"
        ? "Understanding your question…"
        : voiceState === "speaking"
          ? "Your AI teacher is explaining…"
          : "What would you like to learn today?";

  const isBusy = voiceState === "processing" || voiceState === "speaking";

  return (
    <div className="flex flex-col items-center">
      {/* Full-Screen Futuristic Aurora Hero */}
      <section className="flex w-full max-w-4xl flex-col items-center pb-6 pt-2 text-center sm:pb-6 sm:pt-3">
        <span className="font-mono-label inline-flex items-center gap-2 rounded-full border border-white/15 bg-white/5 px-3.5 py-1 text-[10px] text-[#C2C5DA] backdrop-blur-md">
          <span
            className="h-1.5 w-1.5 rounded-full bg-gradient-to-r from-[#783CEB] to-[#FF786B]"
            aria-hidden="true"
          />
          NCERT CLASSES 6–8 · VOICE AI TUTOR
        </span>

        <h1
          className="font-hero mt-3 w-full text-white"
          style={{
            fontSize: "clamp(1.65rem, 4.8vw, 3.6rem)",
            lineHeight: 0.95,
            letterSpacing: "-0.045em",
          }}
        >
          <span className="block">ASK.</span>
          <span className="block">EXPLORE.</span>
          <span className="aurora-text-gradient block pb-1">UNDERSTAND.</span>
        </h1>

        <p className="mt-2.5 max-w-lg text-sm text-[#C2C5DA] sm:text-base">
          Your personal AI teacher. Speak naturally and watch knowledge come alive.
        </p>

        {/* 120px Desktop / 100px Mobile Purple-to-Blue Microphone Centerpiece */}
        <div className="mt-4 flex w-full flex-col items-center">
          <div className="relative flex h-[162px] w-[162px] items-center justify-center sm:h-[194px] sm:w-[194px]">
            {/* Outer Glowing Ring */}
            <motion.span
              aria-hidden="true"
              className="absolute h-[156px] w-[156px] rounded-full border border-[#783CEB]/35 sm:h-[190px] sm:w-[190px]"
              style={{
                boxShadow:
                  voiceState === "listening"
                    ? "0 0 42px rgba(217, 70, 168, 0.38)"
                    : "0 0 36px rgba(120, 60, 235, 0.28)",
              }}
              animate={
                voiceState === "listening"
                  ? { scale: [0.95, 1.14, 0.95], opacity: [0.9, 0.35, 0.9] }
                  : voiceState === "speaking"
                    ? { scale: [0.97, 1.11, 0.97], opacity: [0.85, 0.4, 0.85] }
                    : voiceState === "processing"
                      ? { rotate: 360 }
                      : { scale: [0.97, 1.04, 0.97], opacity: [0.65, 0.3, 0.65] }
              }
              transition={
                voiceState === "processing"
                  ? { duration: 2.8, repeat: Infinity, ease: "linear" }
                  : {
                      duration: voiceState === "listening" || voiceState === "speaking" ? 1.2 : 3.2,
                      repeat: Infinity,
                      ease: "easeInOut",
                    }
              }
            />

            {/* Inner Glowing Ring */}
            <motion.span
              aria-hidden="true"
              className="absolute h-[126px] w-[126px] rounded-full border border-[#2563EB]/45 bg-[#783CEB]/15 backdrop-blur-sm sm:h-[154px] sm:w-[154px]"
              animate={
                voiceState === "listening"
                  ? { scale: [1, 1.09, 1], opacity: [0.95, 0.55, 0.95] }
                  : voiceState === "speaking"
                    ? { scale: [1, 1.08, 1], opacity: [0.9, 0.5, 0.9] }
                    : { scale: [0.99, 1.03, 0.99], opacity: [0.85, 0.55, 0.85] }
              }
              transition={{
                duration: voiceState === "listening" || voiceState === "speaking" ? 0.9 : 2.6,
                repeat: Infinity,
                ease: "easeInOut",
              }}
            />

            {/* Main Microphone Button (120px desktop / 100px mobile) */}
            <motion.button
              type="button"
              onClick={handleTapToSpeak}
              disabled={isBusy}
              whileHover={{
                scale: 1.04,
                boxShadow: "0 0 54px rgba(120, 60, 235, 0.72)",
              }}
              whileTap={{ scale: 0.95 }}
              transition={{ type: "spring", stiffness: 360, damping: 22 }}
              aria-label={
                voiceState === "listening"
                  ? "Stop listening"
                  : voiceState === "processing"
                    ? "Understanding your question"
                    : voiceState === "speaking"
                      ? "Your AI teacher is explaining"
                      : "Tap to Speak"
              }
              style={{
                background:
                  voiceState === "listening"
                    ? "linear-gradient(135deg, #D946A8 0%, #FF786B 100%)"
                    : "linear-gradient(135deg, #783CEB 0%, #2563EB 100%)",
              }}
              className="relative z-10 flex h-[100px] w-[100px] cursor-pointer items-center justify-center rounded-full text-white shadow-[0_18px_46px_-8px_rgba(120,60,235,0.65)] transition-all focus-visible:outline-none focus-visible:ring-4 focus-visible:ring-[#783CEB]/50 disabled:cursor-wait sm:h-[120px] sm:w-[120px]"
            >
              {voiceState === "processing" ? (
                <Loader2 className="h-10 w-10 animate-spin sm:h-12 sm:w-12" aria-hidden="true" />
              ) : voiceState === "speaking" ? (
                <Volume2 className="h-10 w-10 sm:h-12 sm:w-12" aria-hidden="true" />
              ) : voiceState === "listening" ? (
                <MicOff className="h-10 w-10 sm:h-12 sm:w-12" aria-hidden="true" />
              ) : (
                <Mic className="h-10 w-10 sm:h-12 sm:w-12" aria-hidden="true" />
              )}
            </motion.button>
          </div>

          {/* Voice Interaction Status */}
          <AnimatePresence mode="wait">
            <motion.p
              key={statusHeadline}
              initial={{ opacity: 0, y: 4 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -4 }}
              transition={{ duration: 0.16 }}
              className="font-display mt-3 text-base font-bold text-white sm:text-lg"
            >
              {statusHeadline}
            </motion.p>
          </AnimatePresence>

          <p className="mt-0.5 text-xs text-[#C2C5DA]">
            {voiceState === "listening"
              ? "Tap the microphone again to finish speaking."
              : "Tap to Speak — Hindi, English, or Hinglish."}
          </p>

          {/* Dynamic Aurora Waveform */}
          <div className="mt-3.5 flex h-6 items-center justify-center gap-1" aria-hidden="true">
            {WAVE_BARS.map((bar, idx) => {
              const peak =
                voiceState === "listening"
                  ? Math.max(10, Math.round(bar.scale * Math.max(18, micLevel * 0.3)))
                  : voiceState === "speaking"
                    ? Math.round(bar.scale * 22)
                    : voiceState === "processing"
                      ? 7
                      : Math.max(5, Math.round(bar.scale * 12));
              return (
                <motion.span
                  key={idx}
                  className="w-[3px] rounded-full"
                  style={{
                    backgroundColor: bar.color,
                    opacity: voiceState === "listening" || voiceState === "speaking" ? 1 : 0.65,
                  }}
                  animate={
                    voiceState === "processing"
                      ? { opacity: [0.35, 1, 0.35], height: "6px" }
                      : { height: ["4px", `${peak}px`, "4px"] }
                  }
                  transition={{
                    duration:
                      voiceState === "listening" || voiceState === "speaking" ? 0.55 : 1.9,
                    repeat: Infinity,
                    delay: idx * 0.065,
                    ease: "easeInOut",
                  }}
                />
              );
            })}
          </div>

          <span className="font-mono-label mt-2 text-[9px] text-[#C2C5DA]/75">
            HI · EN · HINGLISH
          </span>

          {liveTranscript ? (
            <div
              aria-live="polite"
              className="aurora-glass mt-3 px-4 py-1.5 text-sm font-medium text-white"
            >
              “{liveTranscript}”
            </div>
          ) : null}

          {errorMessage ? (
            <p role="alert" className="mt-2.5 text-xs font-medium text-[#FF786B]">
              {errorMessage}
            </p>
          ) : null}

          {/* Secondary Actions */}
          <div className="mt-4 flex flex-wrap items-center justify-center gap-x-4 gap-y-1 text-xs font-medium text-[#C2C5DA]">
            <button
              type="button"
              onClick={() => setShowTextInput((s) => !s)}
              className="inline-flex min-h-8 cursor-pointer items-center gap-1.5 rounded-lg px-2.5 py-1 transition hover:bg-white/10 hover:text-white"
            >
              <Keyboard className="h-3.5 w-3.5" aria-hidden="true" />
              Type a question instead
            </button>
            <span className="hidden text-white/20 sm:inline" aria-hidden="true">
              •
            </span>
            <a
              href="#topics"
              className="inline-flex min-h-8 items-center gap-1 rounded-lg px-2.5 py-1 transition hover:bg-white/10 hover:text-white"
            >
              Explore popular lessons
              <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
            </a>
          </div>

          {/* Inline Text Input Fallback */}
          <AnimatePresence>
            {showTextInput ? (
              <motion.form
                initial={{ opacity: 0, y: 6 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: 4 }}
                transition={{ duration: 0.16 }}
                onSubmit={handleTypedSubmit}
                className="mt-3 flex w-full max-w-lg flex-col gap-2 sm:flex-row"
              >
                <label htmlFor="home-question-input" className="sr-only">
                  Type your question
                </label>
                <input
                  ref={textInputRef}
                  id="home-question-input"
                  type="text"
                  value={typedQuestion}
                  onChange={(e) => setTypedQuestion(e.target.value)}
                  placeholder="Ask anything! e.g., Explain how the human heart works in Hindi..."
                  className="min-h-10 flex-1 rounded-xl border border-white/15 bg-white/10 px-3.5 text-sm text-white placeholder:text-[#C2C5DA]/70 focus:border-[#783CEB] focus:bg-white/15 focus:outline-none"
                />
                <button
                  type="submit"
                  disabled={!typedQuestion.trim() || isBusy}
                  className="font-display inline-flex min-h-10 cursor-pointer items-center justify-center gap-1.5 rounded-xl bg-gradient-to-r from-[#783CEB] to-[#2563EB] px-4 text-sm font-semibold text-white transition hover:brightness-110 disabled:opacity-50"
                >
                  Ask Teacher
                  <ArrowRight className="h-4 w-4" aria-hidden="true" />
                </button>
              </motion.form>
            ) : null}
          </AnimatePresence>
        </div>
      </section>

      {/* Explore Lessons (Dark Glass Subject Cards) */}
      <section
        id="topics"
        className="w-full max-w-4xl border-t border-white/10 pb-4 pt-6 scroll-mt-16"
      >
        <h2 className="font-mono-label text-center text-[11px] text-[#C2C5DA]">
          Explore something interesting
        </h2>

        <div className="mt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          {POPULAR_TOPICS.map((topic) => (
            <Link
              key={topic.title}
              href={`/classroom?q=${encodeURIComponent(topic.query)}`}
              className={`aurora-glass group flex items-center gap-3 p-3 transition hover:-translate-y-0.5 hover:bg-white/10 ${topic.accent}`}
            >
              {topic.illustration}
              <div className="min-w-0">
                <p className="font-display truncate text-sm font-bold text-white">
                  {topic.title}
                </p>
                <p className="font-mono-label mt-0.5 text-[10px] text-[#C2C5DA]">
                  {topic.subject}
                </p>
              </div>
            </Link>
          ))}
        </div>
      </section>
    </div>
  );
}
