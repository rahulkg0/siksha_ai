"use client";

import React, { useCallback, useEffect, useRef, useState } from "react";
import {
  Captions,
  Film,
  Loader2,
  Play,
  RefreshCw,
  RotateCcw,
  Sparkles,
} from "lucide-react";
import {
  fetchHealthStatus,
  fetchVideoJobStatus,
  generateExplainerVideo,
  getApiBaseUrl,
} from "@/lib/api";
import type { TeachingResponse, VideoJobResponse } from "@/lib/types";
import { Badge, Button, Card } from "@/components/ui/primitives";

interface VideoExplainerPlayerProps {
  lesson: TeachingResponse;
  classLevel: 6 | 7 | 8;
  autoGenerate?: boolean;
}

const SPEED_OPTIONS = [0.75, 1, 1.25, 1.5];

export function VideoExplainerPlayer({
  lesson,
  classLevel,
  autoGenerate = true,
}: VideoExplainerPlayerProps) {
  const [job, setJob] = useState<VideoJobResponse | null>(null);
  const [isPolling, setIsPolling] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [playbackRate, setPlaybackRate] = useState(1);
  const [showCaptions, setShowCaptions] = useState(true);
  const [currentTime, setCurrentTime] = useState(0);

  const videoRef = useRef<HTMLVideoElement | null>(null);
  const pollTimerRef = useRef<number | null>(null);
  const autoTriggeredKeyRef = useRef<string>("");

  const stopPolling = useCallback(() => {
    if (pollTimerRef.current !== null) {
      window.clearInterval(pollTimerRef.current);
      pollTimerRef.current = null;
    }
    setIsPolling(false);
  }, []);

  useEffect(() => {
    return () => stopPolling();
  }, [stopPolling]);

  const startGeneration = useCallback(
    async (forceRegenerate = false) => {
      stopPolling();
      setError(null);
      try {
        const initial = await generateExplainerVideo({
          question: lesson.topic_title || lesson.visual_plan.title,
          subject: lesson.subject,
          class_level: classLevel,
          explanation: lesson.summary_text,
          language: lesson.detected_language,
          narration_script: lesson.narration_text,
          visual_scenes: lesson.visual_plan.steps.map((s) => ({
            title: s.title,
            caption: s.narration_segment,
            narration_segment: s.narration_segment,
            formula_or_key_term: s.formula_or_key_term,
            highlight_ids: s.highlight_ids,
          })),
          force_regenerate: forceRegenerate,
        });
        setJob(initial);

        if (initial.status !== "completed" && initial.status !== "failed") {
          setIsPolling(true);
          pollTimerRef.current = window.setInterval(async () => {
            try {
              const updated = await fetchVideoJobStatus(initial.job_id);
              setJob(updated);
              if (updated.status === "completed" || updated.status === "failed") {
                stopPolling();
                if (updated.status === "failed") {
                  setError(updated.error_message || "Video rendering failed.");
                }
              }
            } catch (err) {
              stopPolling();
              setError(err instanceof Error ? err.message : "Failed to check video status.");
            }
          }, 2000);
        } else if (initial.status === "failed") {
          setError(initial.error_message || "Video rendering failed.");
        }
      } catch (err) {
        setError(err instanceof Error ? err.message : "Could not start video generation.");
      }
    },
    [classLevel, lesson, stopPolling]
  );

  // Automatically generate an answer-aligned HyperFrames explainer video for every answer
  useEffect(() => {
    const lessonKey = `${lesson.session_id}|${lesson.topic_slug}|${lesson.detected_language}|${lesson.narration_text.slice(0, 80)}`;
    if (autoTriggeredKeyRef.current === lessonKey) return;
    autoTriggeredKeyRef.current = lessonKey;

    stopPolling();
    setJob(null);
    setError(null);
    setCurrentTime(0);

    if (autoGenerate) {
      fetchHealthStatus()
        .then((health) => {
          if (health.video_renderer_available) {
            void startGeneration(false);
          } else {
            setError(
              health.neural_tts_configured
                ? "Server MP4 rendering requires HyperFrames CLI in this runtime. Interactive VisualStage animations are active below."
                : "Demo Mode: Server neural TTS (ElevenLabs/Sarvam/OpenAI) is not configured. Interactive VisualStage diagrams and Browser SpeechSynthesis are active below."
            );
          }
        })
        .catch(() => {
          void startGeneration(false);
        });
    }
  }, [autoGenerate, lesson, startGeneration, stopPolling]);

  useEffect(() => {
    if (videoRef.current) {
      videoRef.current.playbackRate = playbackRate;
    }
  }, [playbackRate]);

  useEffect(() => {
    const vid = videoRef.current;
    if (!vid || !vid.textTracks || vid.textTracks.length === 0) return;
    vid.textTracks[0].mode = showCaptions ? "showing" : "hidden";
  }, [showCaptions, job?.video_url]);

  const seekToScene = (startSeconds: number) => {
    const vid = videoRef.current;
    if (!vid) return;
    vid.currentTime = startSeconds;
    vid.play().catch(() => {});
  };

  const replayVideo = () => {
    const vid = videoRef.current;
    if (!vid) return;
    vid.currentTime = 0;
    vid.play().catch(() => {});
  };

  const apiBase = getApiBaseUrl();
  const activeScene = job?.scenes.find(
    (sc) => currentTime >= sc.start_seconds && currentTime < sc.start_seconds + sc.duration_seconds
  );

  return (
    <Card className="mt-4 flex flex-col gap-3.5 border-white/15 bg-[#0E1430]/90 p-4 backdrop-blur-xl">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2.5">
          <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-gradient-to-br from-[#783CEB] to-[#EC4899] text-white">
            <Film className="h-4 w-4" aria-hidden="true" />
          </span>
          <div>
            <h3 className="text-sm font-bold text-white">
              AI Explainer Video (HyperFrames MP4)
            </h3>
            <p className="text-xs text-[#C2C5DA]">
              Render a narrated MP4 lesson with animated diagrams &amp; subtitles
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          {job?.cached ? <Badge variant="green">Cached</Badge> : null}
          {job?.status === "completed" ? (
            <Button
              variant="outline"
              size="sm"
              onClick={() => startGeneration(true)}
              disabled={isPolling}
            >
              <RefreshCw className="h-3.5 w-3.5" aria-hidden="true" />
              Re-render
            </Button>
          ) : (
            <Button
              variant="primary"
              size="sm"
              onClick={() => startGeneration(false)}
              disabled={isPolling}
            >
              {isPolling ? (
                <Loader2 className="h-3.5 w-3.5 animate-spin" aria-hidden="true" />
              ) : (
                <Sparkles className="h-3.5 w-3.5" aria-hidden="true" />
              )}
              {isPolling ? "Rendering Video..." : "Generate Explainer Video"}
            </Button>
          )}
        </div>
      </div>

      {error ? (
        <div
          role="status"
          className="rounded-lg border border-indigo-400/30 bg-indigo-500/10 px-3 py-2 text-xs text-indigo-100"
        >
          {error.includes("server-side neural TTS")
            ? "Demo Mode: Server neural TTS (ElevenLabs) is not configured. Interactive VisualStage animations and browser voice narration are active below."
            : error}
        </div>
      ) : null}

      {job && job.status !== "completed" && job.status !== "failed" ? (
        <div className="flex flex-col gap-2 rounded-xl border border-white/10 bg-white/5 p-3">
          <div className="flex items-center justify-between text-xs font-medium text-[#E2E8F0]">
            <span>{job.current_stage}</span>
            <span>{job.progress_pct}%</span>
          </div>
          <div className="h-2 w-full overflow-hidden rounded-full bg-white/10">
            <div
              className="h-full rounded-full bg-gradient-to-r from-[#783CEB] to-[#EC4899] transition-all duration-500"
              style={{ width: `${job.progress_pct}%` }}
            />
          </div>
        </div>
      ) : null}

      {job?.status === "completed" && job.video_url ? (
        <div className="flex flex-col gap-3">
          <div className="relative overflow-hidden rounded-xl border border-white/15 bg-black">
            <video
              ref={videoRef}
              controls
              autoPlay
              playsInline
              poster={job.thumbnail_url ? `${apiBase}${job.thumbnail_url}` : undefined}
              src={`${apiBase}${job.video_url}`}
              onTimeUpdate={(e) => setCurrentTime(e.currentTarget.currentTime)}
              className="aspect-video w-full"
            >
              {job.captions_url ? (
                <track
                  kind="subtitles"
                  src={`${apiBase}${job.captions_url}`}
                  srcLang={job.language}
                  label={job.language.toUpperCase()}
                  default
                />
              ) : null}
            </video>
          </div>

          {showCaptions && activeScene ? (
            <div className="rounded-lg border border-white/10 bg-black/50 px-3 py-2 text-center text-xs font-medium text-white">
              {activeScene.caption_text || activeScene.narration}
            </div>
          ) : null}

          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <Button variant="outline" size="sm" onClick={replayVideo}>
                <RotateCcw className="h-3.5 w-3.5" aria-hidden="true" />
                Replay
              </Button>
              <Button
                variant={showCaptions ? "primary" : "outline"}
                size="sm"
                onClick={() => setShowCaptions((v) => !v)}
              >
                <Captions className="h-3.5 w-3.5" aria-hidden="true" />
                {showCaptions ? "Captions On" : "Captions Off"}
              </Button>
            </div>

            <div className="flex items-center gap-1.5">
              <span className="text-xs text-[#C2C5DA]">Speed:</span>
              {SPEED_OPTIONS.map((spd) => (
                <button
                  key={spd}
                  type="button"
                  onClick={() => setPlaybackRate(spd)}
                  className={`rounded-md px-2 py-1 text-xs font-semibold transition ${
                    playbackRate === spd
                      ? "bg-[#783CEB] text-white"
                      : "bg-white/10 text-[#C2C5DA] hover:bg-white/20"
                  }`}
                >
                  {spd}x
                </button>
              ))}
            </div>
          </div>

          {job.scenes.length > 0 ? (
            <div className="flex flex-col gap-1.5">
              <span className="text-xs font-semibold text-[#C2C5DA]">
                Scene Navigation ({job.duration_seconds.toFixed(1)}s total)
              </span>
              <div className="grid gap-1.5 sm:grid-cols-2 lg:grid-cols-3">
                {job.scenes.map((sc) => {
                  const isActive = activeScene?.scene_number === sc.scene_number;
                  return (
                    <button
                      key={sc.scene_number}
                      type="button"
                      onClick={() => seekToScene(sc.start_seconds)}
                      className={`flex items-center gap-2 rounded-lg border px-2.5 py-2 text-left text-xs transition ${
                        isActive
                          ? "border-[#783CEB] bg-[#783CEB]/25 text-white"
                          : "border-white/10 bg-white/5 text-[#C2C5DA] hover:bg-white/10"
                      }`}
                    >
                      <Play className="h-3 w-3 shrink-0" aria-hidden="true" />
                      <div className="min-w-0 flex-1">
                        <div className="truncate font-semibold">{sc.title}</div>
                        <div className="text-[10px] opacity-75">
                          {sc.start_seconds.toFixed(1)}s • {sc.duration_seconds.toFixed(1)}s
                        </div>
                      </div>
                    </button>
                  );
                })}
              </div>
            </div>
          ) : null}
        </div>
      ) : null}
    </Card>
  );
}
