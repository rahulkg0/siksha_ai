"use client";

import React, { useState } from "react";
import { motion } from "framer-motion";
import {
  AlertCircle,
  Loader2,
  Mic,
  MicOff,
  RotateCcw,
  Send,
  Square,
  Volume2,
} from "lucide-react";
import type { LanguageCode } from "@/lib/types";
import { Badge, Button, Card } from "@/components/ui/primitives";
import type { TutorVoiceState } from "./useVoiceTutor";

interface VoiceControllerProps {
  voiceState: TutorVoiceState;
  errorMessage: string | null;
  liveTranscript: string;
  micLevel: number;
  preferredLanguage: LanguageCode;
  speechRate: number;
  hasLesson: boolean;
  onLanguageChange: (lang: LanguageCode) => void;
  onRateChange: (rate: number) => void;
  onAskText: (question: string) => void;
  onStartListening: () => void;
  onStopListening: () => void;
  onInterrupt: () => void;
  onReplay: () => void;
}

export const VOICE_STATE_META: Record<
  TutorVoiceState,
  { label: string; variant: "indigo" | "orange" | "green" | "amber" | "slate" }
> = {
  idle: { label: "Ready to listen", variant: "slate" },
  listening: { label: "Listening…", variant: "orange" },
  processing: { label: "Understanding question…", variant: "indigo" },
  generating: { label: "Generating ElevenLabs voice…", variant: "indigo" },
  playing: { label: "Playing lesson", variant: "green" },
  speaking: { label: "AI Teacher speaking", variant: "green" },
  waiting_for_response: { label: "Waiting for student response", variant: "amber" },
  error: { label: "Needs attention", variant: "amber" },
};

const QUICK_PROMPTS = [
  "Why does the Moon change its shape?",
  "Explain how the human heart works in Hindi",
  "How does electricity reach our homes?",
  "Solve 2x + 3 = 11 step by step",
  "Explain equivalent fractions",
];

const WAVE_BARS = [0.4, 0.85, 0.55, 1, 0.7, 0.9, 0.5];

export function VoiceController({
  voiceState,
  errorMessage,
  liveTranscript,
  micLevel,
  preferredLanguage,
  speechRate,
  hasLesson,
  onLanguageChange,
  onRateChange,
  onAskText,
  onStartListening,
  onStopListening,
  onInterrupt,
  onReplay,
}: VoiceControllerProps) {
  const [textInput, setTextInput] = useState("");
  const meta = VOICE_STATE_META[voiceState];
  const isBusy = voiceState === "processing" || voiceState === "generating";
  const isActiveAudio = voiceState === "speaking" || voiceState === "playing";

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!textInput.trim()) return;
    onAskText(textInput.trim());
    setTextInput("");
  };

  return (
    <Card className="flex flex-col gap-3.5 border-white/15 bg-[#0E1430]/85 p-4 backdrop-blur-xl sm:p-5">
      {/* Status + Waveform + Playback Settings */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap items-center gap-2.5">
          <Badge variant={meta.variant} data-testid="voice-state-badge">
            {isBusy ? (
              <Loader2 className="h-3.5 w-3.5 animate-spin" aria-hidden="true" />
            ) : isActiveAudio ? (
              <Volume2 className="h-3.5 w-3.5" aria-hidden="true" />
            ) : voiceState === "error" ? (
              <AlertCircle className="h-3.5 w-3.5" aria-hidden="true" />
            ) : (
              <Mic className="h-3.5 w-3.5" aria-hidden="true" />
            )}
            {meta.label}
          </Badge>

          {voiceState === "listening" || isActiveAudio ? (
            <div className="flex h-5 items-center gap-0.5" aria-hidden="true">
              {WAVE_BARS.map((scale, i) => (
                <motion.span
                  key={i}
                  className="w-1 rounded-full bg-gradient-to-t from-[#783CEB] to-[#D946A8]"
                  animate={{
                    height: [
                      "4px",
                      `${Math.max(6, Math.round(scale * (voiceState === "listening" ? Math.max(10, micLevel / 5) : 18)))}px`,
                      "4px",
                    ],
                  }}
                  transition={{
                    duration: 0.65,
                    repeat: Infinity,
                    delay: i * 0.07,
                  }}
                />
              ))}
            </div>
          ) : null}

          {liveTranscript ? (
            <span className="text-xs font-medium text-[#C2C5DA]">
              Asked: <strong className="text-white">&ldquo;{liveTranscript}&rdquo;</strong>
            </span>
          ) : null}
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <label className="sr-only" htmlFor="voice-lang-select">
            Voice Language
          </label>
          <select
            id="voice-lang-select"
            value={preferredLanguage}
            onChange={(e) => onLanguageChange(e.target.value as LanguageCode)}
            className="min-h-9 rounded-lg border border-white/15 bg-white/10 px-2.5 text-xs font-semibold text-white focus:border-[#783CEB] focus:outline-none"
          >
            <option value="hinglish" className="bg-[#0E1430] text-white">Hinglish</option>
            <option value="hi" className="bg-[#0E1430] text-white">Hindi (हिन्दी)</option>
            <option value="en" className="bg-[#0E1430] text-white">English (India)</option>
          </select>

          <label className="sr-only" htmlFor="voice-rate-select">
            Narration Speed
          </label>
          <select
            id="voice-rate-select"
            value={speechRate}
            onChange={(e) => onRateChange(Number(e.target.value))}
            className="min-h-9 rounded-lg border border-white/15 bg-white/10 px-2.5 text-xs font-semibold text-white focus:border-[#783CEB] focus:outline-none"
          >
            <option value={0.75} className="bg-[#0E1430] text-white">0.75x Slow</option>
            <option value={0.95} className="bg-[#0E1430] text-white">0.95x Normal</option>
            <option value={1.1} className="bg-[#0E1430] text-white">1.1x Fast</option>
          </select>
        </div>
      </div>

      {errorMessage ? (
        <div
          role="alert"
          className="rounded-lg border border-amber-400/30 bg-amber-500/15 px-3.5 py-2 text-xs font-medium text-amber-100"
        >
          {errorMessage}
        </div>
      ) : null}

      {/* Docked Microphone + Text Input + Playback Controls */}
      <form onSubmit={handleSubmit} className="flex flex-col gap-2 sm:flex-row sm:items-center">
        <div className="flex items-center gap-2">
          {voiceState === "listening" ? (
            <Button variant="danger" size="md" onClick={onStopListening}>
              <MicOff className="h-4 w-4" aria-hidden="true" />
              Stop
            </Button>
          ) : (
            <motion.div whileTap={{ scale: 0.97 }}>
              <Button
                variant="accent"
                size="md"
                onClick={onStartListening}
                disabled={isBusy}
              >
                <Mic className="h-4 w-4" aria-hidden="true" />
                Speak Question
              </Button>
            </motion.div>
          )}

          {isActiveAudio ? (
            <Button variant="outline" size="md" onClick={onInterrupt}>
              <Square className="h-3.5 w-3.5 fill-current" aria-hidden="true" />
              Interrupt
            </Button>
          ) : null}

          {hasLesson && !isActiveAudio ? (
            <Button variant="outline" size="md" onClick={onReplay}>
              <RotateCcw className="h-4 w-4" aria-hidden="true" />
              Replay
            </Button>
          ) : null}
        </div>

        <div className="flex flex-1 gap-2">
          <label htmlFor="question-fallback-input" className="sr-only">
            Type your educational question in Hindi, English, or Hinglish
          </label>
          <input
            id="question-fallback-input"
            type="text"
            value={textInput}
            onChange={(e) => setTextInput(e.target.value)}
            placeholder="Ask ANY science, math, history or geography question..."
            className="min-h-11 flex-1 rounded-xl border border-white/15 bg-white/10 px-3.5 text-sm text-white placeholder:text-[#C2C5DA]/60 focus:border-[#783CEB] focus:outline-none"
          />
          <Button
            type="submit"
            variant="primary"
            size="md"
            disabled={!textInput.trim() || isBusy}
          >
            <Send className="h-4 w-4" aria-hidden="true" />
            Ask
          </Button>
        </div>
      </form>

      {/* Starter Prompt Pills */}
      {!hasLesson ? (
        <div className="flex flex-wrap items-center gap-1.5">
          <span className="text-[11px] font-semibold text-[#C2C5DA]">Try asking:</span>
          {QUICK_PROMPTS.map((q) => (
            <button
              key={q}
              type="button"
              onClick={() => onAskText(q)}
              disabled={isBusy}
              className="min-h-8 cursor-pointer rounded-full border border-white/15 bg-white/5 px-3 py-1 text-xs font-medium text-[#C2C5DA] transition hover:border-[#783CEB]/60 hover:bg-white/15 hover:text-white disabled:opacity-50"
            >
              {q}
            </button>
          ))}
        </div>
      ) : null}
    </Card>
  );
}
