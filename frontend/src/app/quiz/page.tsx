"use client";

import React, { Suspense, useCallback, useEffect, useState } from "react";
import { useSearchParams } from "next/navigation";
import Link from "next/link";
import { motion } from "framer-motion";
import {
  ArrowLeft,
  ArrowRight,
  CheckCircle2,
  HelpCircle,
  PlayCircle,
  RotateCcw,
  Trophy,
  XCircle,
} from "lucide-react";
import {
  ensureDemoSession,
  fetchCurriculumCatalog,
  generateQuiz,
  submitQuiz,
} from "@/lib/api";
import type {
  CurriculumTopicItem,
  LanguageCode,
  QuizGenerateResponse,
  QuizSubmitResponse,
} from "@/lib/types";
import { Badge, Button, Card, ProgressBar, Skeleton } from "@/components/ui/primitives";

const OPTION_LETTERS = ["A", "B", "C", "D"];

function QuizContent() {
  const searchParams = useSearchParams();
  const [topics, setTopics] = useState<CurriculumTopicItem[]>([]);
  const [selectedSlug, setSelectedSlug] = useState<string>(
    searchParams.get("topic") || "photosynthesis"
  );
  const [classLevel, setClassLevel] = useState<6 | 7 | 8>(7);
  const [language, setLanguage] = useState<LanguageCode>("hinglish");
  const [quiz, setQuiz] = useState<QuizGenerateResponse | null>(null);
  const [currentIdx, setCurrentIdx] = useState(0);
  const [answers, setAnswers] = useState<Record<string, number>>({});
  const [showHints, setShowHints] = useState<Record<string, boolean>>({});
  const [result, setResult] = useState<QuizSubmitResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const loadQuiz = useCallback(
    async (slug: string, cls: 6 | 7 | 8, lang: LanguageCode, catalog: CurriculumTopicItem[]) => {
      setLoading(true);
      setErrorMsg(null);
      setResult(null);
      setAnswers({});
      setShowHints({});
      setCurrentIdx(0);
      try {
        await ensureDemoSession();
        const topicMeta = catalog.find((t) => t.topic_slug === slug);
        const res = await generateQuiz({
          subject: topicMeta?.subject || searchParams.get("subject") || "Science",
          topic_slug: slug,
          class_level: cls,
          language: lang,
          num_questions: 4,
        });
        setQuiz(res);
      } catch (err) {
        setErrorMsg(err instanceof Error ? err.message : "Could not generate quiz.");
      } finally {
        setLoading(false);
      }
    },
    [searchParams]
  );

  useEffect(() => {
    let active = true;
    Promise.all([ensureDemoSession(), fetchCurriculumCatalog()])
      .then(([profile, catalog]) => {
        if (!active) return;
        setTopics(catalog);
        const cls = (profile.class_level as 6 | 7 | 8) || 7;
        setClassLevel(cls);
        setLanguage(profile.preferred_language);
        loadQuiz(selectedSlug, cls, profile.preferred_language, catalog);
      })
      .catch((err: Error) => {
        if (!active) return;
        setErrorMsg(err.message);
        setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [loadQuiz, selectedSlug]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!quiz) return;
    setLoading(true);
    setErrorMsg(null);
    try {
      const res = await submitQuiz({
        subject: quiz.subject,
        topic_slug: quiz.topic_slug,
        topic_title: quiz.topic_title,
        class_level: classLevel,
        language,
        answers,
      });
      setResult(res);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Quiz submission failed.");
    } finally {
      setLoading(false);
    }
  };

  const activeQuestion = quiz?.questions[currentIdx];
  const answeredCount = Object.keys(answers).length;
  const totalCount = quiz?.questions.length ?? 0;

  return (
    <motion.div
      initial={{ opacity: 0, y: 6 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.2 }}
      className="mx-auto flex max-w-4xl flex-col gap-6"
    >
      {/* Header */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-white">Practice Quiz</h1>
          <p className="text-sm text-[#C2C5DA]">
            Test concepts and sync your score to My Progress.
          </p>
        </div>
        <Link href="/dashboard">
          <Button variant="outline" size="sm">
            View My Progress
          </Button>
        </Link>
      </div>

      {/* Topic & Language Selector */}
      <Card className="flex flex-wrap items-end gap-3 bg-white/5 p-4">
        <div className="min-w-56 flex-1">
          <label className="mb-1 block text-xs font-semibold text-[#C2C5DA]" htmlFor="quiz-topic-select">
            Topic
          </label>
          <select
            id="quiz-topic-select"
            value={selectedSlug}
            onChange={(e) => {
              const slug = e.target.value;
              setSelectedSlug(slug);
              loadQuiz(slug, classLevel, language, topics);
            }}
            className="min-h-10 w-full rounded-lg border border-white/15 bg-white/10 px-3 text-sm font-medium text-white focus:border-[#783CEB] focus:outline-none"
          >
            {topics.length > 0 ? (
              topics.map((t) => (
                <option key={t.topic_slug} value={t.topic_slug} className="bg-[#0E1430] text-white">
                  {t.subject}: {t.topic_title}
                </option>
              ))
            ) : (
              <option value="photosynthesis" className="bg-[#0E1430] text-white">Science: Photosynthesis</option>
            )}
          </select>
        </div>

        <div>
          <label className="mb-1 block text-xs font-semibold text-[#C2C5DA]" htmlFor="quiz-lang-select">
            Language
          </label>
          <select
            id="quiz-lang-select"
            value={language}
            onChange={(e) => {
              const nextLang = e.target.value as LanguageCode;
              setLanguage(nextLang);
              loadQuiz(selectedSlug, classLevel, nextLang, topics);
            }}
            className="min-h-10 rounded-lg border border-white/15 bg-white/10 px-3 text-sm font-medium text-white focus:border-[#783CEB] focus:outline-none"
          >
            <option value="hinglish" className="bg-[#0E1430] text-white">Hinglish</option>
            <option value="hi" className="bg-[#0E1430] text-white">Hindi (हिन्दी)</option>
            <option value="en" className="bg-[#0E1430] text-white">English</option>
          </select>
        </div>

        <Button
          variant="outline"
          size="sm"
          onClick={() => loadQuiz(selectedSlug, classLevel, language, topics)}
          disabled={loading}
        >
          <RotateCcw className="h-3.5 w-3.5" aria-hidden="true" />
          Reset
        </Button>
      </Card>

      {errorMsg ? (
        <Card className="border-red-400/30 bg-red-500/15 text-sm font-semibold text-red-200">
          {errorMsg}
        </Card>
      ) : null}

      {loading && !quiz ? (
        <Card className="flex flex-col gap-4">
          <Skeleton className="h-4 w-40" />
          <Skeleton className="h-8 w-full" />
          <div className="grid gap-3 sm:grid-cols-2">
            <Skeleton className="h-14" />
            <Skeleton className="h-14" />
            <Skeleton className="h-14" />
            <Skeleton className="h-14" />
          </div>
        </Card>
      ) : null}

      {/* Score Summary & Animated Explanations */}
      {result ? (
        <motion.div
          initial={{ opacity: 0, scale: 0.98 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.2 }}
        >
          <Card data-testid="quiz-result-card" className="flex flex-col gap-5">
            <div className="flex flex-wrap items-center justify-between gap-4 border-b border-white/10 pb-5">
              <div className="flex items-center gap-4">
                <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-emerald-500/15 text-emerald-300">
                  <Trophy className="h-8 w-8" aria-hidden="true" />
                </div>
                <div>
                  <Badge variant={result.percentage >= 70 ? "green" : "amber"}>
                    Quiz Complete • Mastery {result.mastery_score}%
                  </Badge>
                  <h2 className="mt-1.5 text-2xl font-bold text-white">
                    {result.score} / {result.total_questions} Correct ({result.percentage}%)
                  </h2>
                  <p className="mt-0.5 text-sm text-[#C2C5DA]">{result.feedback_summary}</p>
                </div>
              </div>

              <div className="w-full sm:w-44">
                <ProgressBar
                  value={result.percentage}
                  label="Accuracy"
                  tone={result.percentage >= 70 ? "green" : "orange"}
                />
              </div>
            </div>

            <div className="flex flex-col gap-3">
              <h3 className="text-sm font-bold uppercase tracking-wider text-[#C2C5DA]">
                Answer Review & Explanations
              </h3>
              {result.review.map((item, idx) => (
                <motion.div
                  key={item.question_id}
                  initial={{ opacity: 0, y: 6 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: idx * 0.05 }}
                  className={`rounded-xl border p-4 ${
                    item.is_correct
                      ? "border-emerald-400/30 bg-emerald-500/15"
                      : "border-amber-400/30 bg-amber-500/15"
                  }`}
                >
                  <div className="flex items-start gap-2.5">
                    {item.is_correct ? (
                      <CheckCircle2 className="mt-0.5 h-5 w-5 shrink-0 text-emerald-400" aria-hidden="true" />
                    ) : (
                      <XCircle className="mt-0.5 h-5 w-5 shrink-0 text-[#FF786B]" aria-hidden="true" />
                    )}
                    <div>
                      <p className="text-sm font-semibold text-white">
                        Q{idx + 1}. {item.prompt}
                      </p>
                      <p className="mt-1 text-xs font-medium text-[#C2C5DA]">
                        {item.explanation}
                      </p>
                    </div>
                  </div>
                </motion.div>
              ))}
            </div>

            <div className="flex flex-wrap gap-3 pt-1">
              <Link
                href={`/classroom?q=${encodeURIComponent(
                  topics.find((t) => t.topic_slug === selectedSlug)?.sample_questions[0] ||
                    quiz?.topic_title ||
                    "Explain photosynthesis"
                )}`}
              >
                <Button variant="primary" size="md">
                  <PlayCircle className="h-4 w-4" aria-hidden="true" />
                  Replay Visual Lesson
                </Button>
              </Link>
              <Button
                variant="outline"
                size="md"
                onClick={() => loadQuiz(selectedSlug, classLevel, language, topics)}
              >
                Try Again
              </Button>
            </div>
          </Card>
        </motion.div>
      ) : null}

      {/* Stepped Question Flow */}
      {quiz && activeQuestion && !result ? (
        <form onSubmit={handleSubmit} className="flex flex-col gap-4">
          <Card className="flex flex-col gap-5">
            {/* Progress Indicator */}
            <div className="flex flex-col gap-2">
              <div className="font-mono-label flex items-center justify-between text-[11px] text-[#C2C5DA]">
                <span>
                  Question {currentIdx + 1} of {totalCount}
                </span>
                <span>
                  {answeredCount}/{totalCount} answered
                </span>
              </div>
              <ProgressBar value={(answeredCount / Math.max(1, totalCount)) * 100} />

              <div className="mt-1 flex flex-wrap gap-1.5">
                {quiz.questions.map((q, idx) => {
                  const answered = answers[q.id] !== undefined;
                  const active = idx === currentIdx;
                  return (
                    <button
                      key={q.id}
                      type="button"
                      onClick={() => setCurrentIdx(idx)}
                      className={`h-8 min-w-8 cursor-pointer rounded-lg border px-2.5 text-xs font-semibold transition ${
                        active
                          ? "border-[#783CEB] bg-gradient-to-r from-[#783CEB] to-[#2563EB] text-white"
                          : answered
                            ? "border-emerald-400/40 bg-emerald-500/15 text-emerald-300"
                            : "border-white/15 bg-white/5 text-[#C2C5DA]"
                      }`}
                    >
                      Q{idx + 1}
                    </button>
                  );
                })}
              </div>
            </div>

            {/* Active Question Card */}
            <motion.div
              key={activeQuestion.id}
              initial={{ opacity: 0, y: 6 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.14 }}
              className="flex flex-col gap-4"
            >
              <div className="flex flex-wrap items-start justify-between gap-2">
                <h2 className="text-lg font-bold text-white sm:text-xl">
                  {activeQuestion.prompt}
                </h2>
                <button
                  type="button"
                  onClick={() =>
                    setShowHints((prev) => ({
                      ...prev,
                      [activeQuestion.id]: !prev[activeQuestion.id],
                    }))
                  }
                  className="inline-flex min-h-9 cursor-pointer items-center gap-1.5 rounded-lg bg-[#783CEB]/20 px-3 text-xs font-semibold text-[#D8B4FE] hover:bg-[#783CEB]/30"
                >
                  <HelpCircle className="h-3.5 w-3.5" aria-hidden="true" />
                  {showHints[activeQuestion.id] ? "Hide Hint" : "Show Hint"}
                </button>
              </div>

              {showHints[activeQuestion.id] ? (
                <p className="rounded-xl border border-amber-400/30 bg-amber-500/15 px-3.5 py-2.5 text-xs font-medium text-amber-100">
                  Hint: {activeQuestion.hint}
                </p>
              ) : null}

              <div className="grid gap-2.5 sm:grid-cols-2">
                {activeQuestion.options.map((opt, optIdx) => {
                  const chosen = answers[activeQuestion.id] === optIdx;
                  return (
                    <label
                      key={optIdx}
                      className={`flex min-h-13 cursor-pointer items-center gap-3 rounded-xl border p-3.5 text-sm font-medium transition ${
                        chosen
                          ? "border-[#783CEB] bg-[#783CEB]/25 text-white ring-1 ring-[#783CEB]"
                          : "border-white/15 bg-white/5 text-[#C2C5DA] hover:border-white/30 hover:bg-white/10 hover:text-white"
                      }`}
                    >
                      <input
                        type="radio"
                        name={activeQuestion.id}
                        checked={chosen}
                        onChange={() =>
                          setAnswers((prev) => ({ ...prev, [activeQuestion.id]: optIdx }))
                        }
                        className="sr-only"
                      />
                      <span
                        className={`flex h-7 w-7 shrink-0 items-center justify-center rounded-lg text-xs font-bold ${
                          chosen
                            ? "bg-gradient-to-br from-[#783CEB] to-[#2563EB] text-white"
                            : "border border-white/15 bg-white/10 text-[#C2C5DA]"
                        }`}
                      >
                        {OPTION_LETTERS[optIdx] || optIdx + 1}
                      </span>
                      <span>{opt}</span>
                    </label>
                  );
                })}
              </div>
            </motion.div>

            {/* Step Navigation & Submit */}
            <div className="flex flex-wrap items-center justify-between gap-3 border-t border-white/10 pt-4">
              <Button
                type="button"
                variant="outline"
                size="md"
                disabled={currentIdx === 0}
                onClick={() => setCurrentIdx((i) => Math.max(0, i - 1))}
              >
                <ArrowLeft className="h-4 w-4" aria-hidden="true" />
                Previous
              </Button>

              <div className="flex items-center gap-2">
                {currentIdx < totalCount - 1 ? (
                  <Button
                    type="button"
                    variant="secondary"
                    size="md"
                    onClick={() => setCurrentIdx((i) => Math.min(totalCount - 1, i + 1))}
                  >
                    Next
                    <ArrowRight className="h-4 w-4" aria-hidden="true" />
                  </Button>
                ) : null}

                <Button
                  type="submit"
                  variant="accent"
                  size="md"
                  disabled={loading || answeredCount < totalCount}
                >
                  {loading ? "Grading..." : "Submit Quiz"}
                </Button>
              </div>
            </div>
          </Card>
        </form>
      ) : null}
    </motion.div>
  );
}

export default function QuizPage() {
  return (
    <Suspense
      fallback={
        <Card className="mx-auto flex max-w-4xl flex-col gap-4">
          <Skeleton className="h-8 w-52" />
          <Skeleton className="h-64 w-full" />
        </Card>
      }
    >
      <QuizContent />
    </Suspense>
  );
}
