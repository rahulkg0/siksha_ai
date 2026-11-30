"use client";

import React, { useState } from "react";
import { motion } from "framer-motion";
import {
  CheckCircle2,
  HelpCircle,
  Languages,
  Lightbulb,
  ListOrdered,
  Mic,
  Send,
  Sparkles,
  Volume2,
} from "lucide-react";
import type {
  EvaluateAnswerResponse,
  FollowUpAction,
  TeachingResponse,
} from "@/lib/types";
import { Badge, Button, Card } from "@/components/ui/primitives";

interface TeacherDialoguePanelProps {
  lesson: TeachingResponse;
  evaluation: EvaluateAnswerResponse | null;
  isBusy: boolean;
  isSpeaking: boolean;
  onFollowUp: (action: FollowUpAction) => void;
  onSubmitAnswer: (answer: string) => void;
  onSpeakAnswer: (fillAnswer: (text: string) => void) => void;
}

const FOLLOWUPS: Array<{
  action: FollowUpAction;
  label: string;
  icon: React.ComponentType<{ className?: string }>;
}> = [
  { action: "dont_understand", label: "I don't understand", icon: HelpCircle },
  { action: "simple", label: "Simpler analogy", icon: Sparkles },
  { action: "hindi", label: "Explain in Hindi", icon: Languages },
  { action: "example", label: "Real-life example", icon: Lightbulb },
  { action: "another_animation", label: "Different visual", icon: ListOrdered },
];

export function TeacherDialoguePanel({
  lesson,
  evaluation,
  isBusy,
  isSpeaking,
  onFollowUp,
  onSubmitAnswer,
  onSpeakAnswer,
}: TeacherDialoguePanelProps) {
  const [answerText, setAnswerText] = useState("");

  const handleAnswerSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!answerText.trim()) return;
    onSubmitAnswer(answerText.trim());
    setAnswerText("");
  };

  return (
    <div className="flex flex-col gap-4">
      {/* AI Teacher Summary & Conversation */}
      <Card className="flex flex-col gap-4 p-4 sm:p-5">
        <div className="flex flex-wrap items-center justify-between gap-2 border-b border-white/10 pb-3">
          <div className="flex items-center gap-2.5">
            <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-[#783CEB]/20 text-[#D8B4FE]">
              <Volume2 className="h-4 w-4" aria-hidden="true" />
            </span>
            <div>
              <h3 className="text-sm font-bold text-white">AI Teacher Explanation</h3>
              <span className="text-[11px] font-medium text-[#C2C5DA]">
                {isSpeaking ? "Narrating step-by-step..." : `Engine: ${lesson.provider}`}
              </span>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-1.5">
            <Badge variant="indigo">Class {lesson.class_level}</Badge>
            <Badge variant="orange">{lesson.subject}</Badge>
            <Badge variant="green">
              {lesson.detected_language === "hi"
                ? "हिन्दी"
                : lesson.detected_language === "hinglish"
                  ? "Hinglish"
                  : "English"}
            </Badge>
          </div>
        </div>

        <p className="text-sm leading-relaxed text-[#C2C5DA]">{lesson.summary_text}</p>

        {lesson.question_analysis?.teaching_objective ? (
          <div className="rounded-lg border border-white/10 bg-white/5 px-3 py-2 text-[11px] text-[#C2C5DA]">
            <strong className="text-white">Goal:</strong> {lesson.question_analysis.teaching_objective}
          </div>
        ) : null}

        {/* Follow-up Adaptation Actions */}
        <div>
          <p className="font-mono-label mb-2 text-[10px] text-[#C2C5DA]">
            Ask Teacher to Adapt
          </p>
          <div className="flex flex-wrap gap-1.5">
            {FOLLOWUPS.map(({ action, label, icon: Icon }) => (
              <Button
                key={action}
                variant="outline"
                size="sm"
                disabled={isBusy}
                onClick={() => onFollowUp(action)}
              >
                <Icon className="h-3.5 w-3.5 text-[#D8B4FE]" aria-hidden="true" />
                {label}
              </Button>
            ))}
          </div>
        </div>
      </Card>

      {/* Check Understanding Interactive Box */}
      <Card className="flex flex-col gap-3.5 bg-white/5 p-4 sm:p-5">
        <div className="flex items-start gap-2.5">
          <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-[#FF786B]/20 text-[#FF786B]">
            <HelpCircle className="h-4 w-4" aria-hidden="true" />
          </span>
          <div>
            <h3 className="text-sm font-bold text-white">Did you understand?</h3>
            <p className="mt-1 text-sm font-medium text-[#C2C5DA]">{lesson.check_question}</p>
          </div>
        </div>

        <form onSubmit={handleAnswerSubmit} className="flex flex-col gap-2">
          <label htmlFor="check-answer-input" className="sr-only">
            Answer the AI teacher question by speaking or typing
          </label>
          <input
            id="check-answer-input"
            type="text"
            value={answerText}
            onChange={(e) => setAnswerText(e.target.value)}
            placeholder="Speak or type your answer..."
            className="min-h-10 w-full rounded-lg border border-white/15 bg-white/10 px-3.5 text-sm text-white placeholder:text-[#C2C5DA]/60 focus:border-[#783CEB] focus:outline-none"
          />
          <div className="flex flex-wrap gap-2">
            <Button
              type="button"
              variant="outline"
              size="sm"
              disabled={isBusy}
              onClick={() =>
                onSpeakAnswer((spoken) => {
                  setAnswerText(spoken);
                  onSubmitAnswer(spoken);
                })
              }
            >
              <Mic className="h-3.5 w-3.5 text-[#FF786B]" aria-hidden="true" />
              Speak Answer
            </Button>
            <Button
              type="submit"
              variant="primary"
              size="sm"
              disabled={!answerText.trim() || isBusy}
              className="flex-1"
            >
              <Send className="h-3.5 w-3.5" aria-hidden="true" />
              Check Answer
            </Button>
          </div>
        </form>

        {evaluation ? (
          <motion.div
            initial={{ opacity: 0, y: 6 }}
            animate={{ opacity: 1, y: 0 }}
            data-testid="evaluation-feedback-card"
            className={`rounded-xl border p-3.5 ${
              evaluation.is_correct
                ? "border-emerald-400/30 bg-emerald-500/15"
                : "border-amber-400/30 bg-amber-500/15"
            }`}
          >
            <div className="flex flex-wrap items-center justify-between gap-2">
              <p className="flex items-center gap-1.5 text-xs font-bold text-white">
                <CheckCircle2 className="h-4 w-4 text-emerald-400" aria-hidden="true" />
                {evaluation.encouragement}
              </p>
              <Badge variant={evaluation.is_correct ? "green" : "amber"}>
                {Math.round(evaluation.understanding_score * 100)}%
              </Badge>
            </div>
            <p className="mt-1.5 text-xs font-medium text-[#C2C5DA]">
              {evaluation.feedback_text}
            </p>
            {evaluation.understood_concepts.length > 0 ? (
              <p className="mt-1.5 text-[11px] font-semibold text-emerald-300">
                Understood: {evaluation.understood_concepts.join(", ")}
              </p>
            ) : null}
            {evaluation.missing_concepts.length > 0 ? (
              <p className="mt-0.5 text-[11px] font-semibold text-amber-300">
                Missing: {evaluation.missing_concepts.join(", ")}
              </p>
            ) : null}
            {evaluation.next_hint ? (
              <p className="mt-2 rounded-lg border border-white/10 bg-white/10 p-2 text-[11px] font-medium text-white">
                Hint: {evaluation.next_hint}
              </p>
            ) : null}
          </motion.div>
        ) : null}
      </Card>
    </div>
  );
}
