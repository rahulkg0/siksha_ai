"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { motion } from "framer-motion";
import {
  AlertTriangle,
  Award,
  BookOpen,
  Flame,
  PlayCircle,
  Target,
} from "lucide-react";
import { ensureDemoSession, fetchDashboardSummary } from "@/lib/api";
import type { DashboardSummaryResponse } from "@/lib/types";
import { Badge, Button, Card, ProgressBar, Skeleton } from "@/components/ui/primitives";
import { LessonCard } from "@/components/lessons/LessonCard";

const CORE_SUBJECTS = ["Science", "Mathematics", "Social Science", "English"];

export default function DashboardPage() {
  const [summary, setSummary] = useState<DashboardSummaryResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    ensureDemoSession()
      .then(() => fetchDashboardSummary())
      .then((data) => {
        if (!active) return;
        setSummary(data);
      })
      .catch((err: Error) => {
        if (!active) return;
        setErrorMsg(err.message);
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  if (loading) {
    return (
      <div className="flex flex-col gap-6">
        <Skeleton className="h-10 w-64" />
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {[0, 1, 2, 3].map((i) => (
            <Skeleton key={i} className="h-28 rounded-2xl" />
          ))}
        </div>
        <div className="grid gap-6 lg:grid-cols-2">
          <Skeleton className="h-64 rounded-2xl" />
          <Skeleton className="h-64 rounded-2xl" />
        </div>
      </div>
    );
  }

  if (errorMsg || !summary) {
    return (
      <Card className="border-red-400/30 bg-red-500/15 text-sm font-semibold text-red-200">
        {errorMsg || "Unable to load progress dashboard."}
      </Card>
    );
  }

  const activeDates = new Set<string>();
  summary.recent_lessons.forEach((l) => activeDates.add(l.created_at.slice(0, 10)));
  summary.recent_quizzes.forEach((q) => activeDates.add(q.created_at.slice(0, 10)));
  const learningStreakDays = activeDates.size;

  const subjectStats = CORE_SUBJECTS.map((sub) => {
    const items = summary.topic_progress.filter((t) => t.subject === sub);
    const avg = items.length
      ? Math.round(items.reduce((acc, cur) => acc + cur.mastery_score, 0) / items.length)
      : 0;
    return { subject: sub, average: avg, topicsCount: items.length };
  });

  const chartQuizzes = [...summary.recent_quizzes].slice(0, 6).reverse();

  return (
    <motion.div
      initial={{ opacity: 0, y: 6 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.2 }}
      className="flex flex-col gap-8"
    >
      {/* Header */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-white">
            {summary.student_name}&rsquo;s Learning Progress
          </h1>
          <p className="text-sm text-[#C2C5DA]">
            Class {summary.class_level} • Language: {summary.preferred_language} • Subjects:{" "}
            {summary.subjects.join(", ")}
          </p>
        </div>
        <Link href="/classroom">
          <Button variant="primary" size="md">
            <PlayCircle className="h-4 w-4" aria-hidden="true" />
            Open AI Classroom
          </Button>
        </Link>
      </div>

      {/* Top KPI Grid */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Card className="p-5">
          <div className="flex items-center justify-between">
            <span className="font-mono-label text-[10px] text-[#C2C5DA]">Learning Streak</span>
            <Flame className="h-4 w-4 text-[#FF786B]" aria-hidden="true" />
          </div>
          <p className="font-display mt-2 text-2xl font-bold text-white">
            {learningStreakDays} {learningStreakDays === 1 ? "Day" : "Days"}
          </p>
          <p className="mt-1 text-xs text-[#C2C5DA]">Active learning sessions logged</p>
        </Card>

        <Card className="p-5">
          <div className="flex items-center justify-between">
            <span className="font-mono-label text-[10px] text-[#C2C5DA]">Topics Completed</span>
            <BookOpen className="h-4 w-4 text-[#D8B4FE]" aria-hidden="true" />
          </div>
          <p className="font-display mt-2 text-2xl font-bold text-white">
            {summary.topic_progress.length}
          </p>
          <p className="mt-1 text-xs text-[#C2C5DA]">
            Across {summary.total_lessons} classroom sessions
          </p>
        </Card>

        <Card className="p-5">
          <div className="flex items-center justify-between">
            <span className="font-mono-label text-[10px] text-[#C2C5DA]">Quiz Performance</span>
            <Award className="h-4 w-4 text-emerald-400" aria-hidden="true" />
          </div>
          <p className="font-display mt-2 text-2xl font-bold text-white">
            {summary.average_quiz_score}%
          </p>
          <p className="mt-1 text-xs text-[#C2C5DA]">
            Average over {summary.total_quizzes} quiz attempts
          </p>
        </Card>

        <Card className="p-5">
          <div className="flex items-center justify-between">
            <span className="font-mono-label text-[10px] text-[#C2C5DA]">Overall Mastery</span>
            <Target className="h-4 w-4 text-[#60A5FA]" aria-hidden="true" />
          </div>
          <p className="font-display mt-2 text-2xl font-bold text-white">
            {summary.overall_mastery}%
          </p>
          <div className="mt-2">
            <ProgressBar value={summary.overall_mastery} tone="green" />
          </div>
        </Card>
      </div>

      {/* Subject-wise Progress + Quiz Performance Chart */}
      <div className="grid gap-6 lg:grid-cols-12">
        <Card className="flex flex-col gap-4 lg:col-span-6">
          <h2 className="text-base font-bold text-white">Subject-Wise Progress</h2>
          <div className="flex flex-col gap-4">
            {subjectStats.map((s) => (
              <div key={s.subject} className="flex flex-col gap-1">
                <div className="flex items-center justify-between text-xs font-semibold">
                  <span className="text-white">{s.subject}</span>
                  <span className="text-[#C2C5DA]">
                    {s.topicsCount} {s.topicsCount === 1 ? "topic" : "topics"} • {s.average}%
                  </span>
                </div>
                <ProgressBar
                  value={s.average}
                  tone={s.average >= 70 ? "green" : s.average >= 40 ? "indigo" : "orange"}
                />
              </div>
            ))}
          </div>
        </Card>

        <Card className="flex flex-col gap-4 lg:col-span-6">
          <div className="flex items-center justify-between">
            <h2 className="text-base font-bold text-white">Quiz Performance Trend</h2>
            <Badge variant="indigo">{summary.total_quizzes} Attempts</Badge>
          </div>

          {chartQuizzes.length > 0 ? (
            <div className="flex flex-col gap-3">
              <svg
                viewBox="0 0 360 150"
                className="h-40 w-full rounded-xl border border-white/10 bg-[#0B1026]/80 p-2"
                role="img"
                aria-label="Bar chart of recent quiz percentages"
              >
                <defs>
                  <linearGradient id="dash-bar-high" x1="0%" y1="0%" x2="0%" y2="100%">
                    <stop offset="0%" stopColor="#783CEB" />
                    <stop offset="100%" stopColor="#2563EB" />
                  </linearGradient>
                  <linearGradient id="dash-bar-low" x1="0%" y1="0%" x2="0%" y2="100%">
                    <stop offset="0%" stopColor="#D946A8" />
                    <stop offset="100%" stopColor="#FF786B" />
                  </linearGradient>
                </defs>
                {[25, 50, 75, 100].map((tick) => {
                  const y = 122 - (tick / 100) * 100;
                  return (
                    <line
                      key={tick}
                      x1="28"
                      y1={y}
                      x2="348"
                      y2={y}
                      stroke="rgba(255,255,255,0.08)"
                      strokeDasharray="3 3"
                    />
                  );
                })}
                {chartQuizzes.map((q, idx) => {
                  const barW = 34;
                  const gap = 50;
                  const x = 42 + idx * gap;
                  const h = Math.max(8, (q.percentage / 100) * 100);
                  const y = 122 - h;
                  return (
                    <g key={q.attempt_id}>
                      <rect
                        x={x}
                        y={y}
                        width={barW}
                        height={h}
                        rx="6"
                        fill={q.percentage >= 70 ? "url(#dash-bar-high)" : "url(#dash-bar-low)"}
                      />
                      <text
                        x={x + barW / 2}
                        y={y - 5}
                        textAnchor="middle"
                        className="fill-white text-[10px] font-bold"
                      >
                        {Math.round(q.percentage)}%
                      </text>
                      <text
                        x={x + barW / 2}
                        y="138"
                        textAnchor="middle"
                        className="fill-[#C2C5DA] text-[9px] font-semibold"
                      >
                        #{idx + 1}
                      </text>
                    </g>
                  );
                })}
              </svg>

              <div className="flex flex-wrap gap-2">
                {chartQuizzes.map((q) => (
                  <span
                    key={q.attempt_id}
                    className="rounded-lg border border-white/10 bg-white/5 px-2.5 py-1 text-xs font-medium text-[#C2C5DA]"
                  >
                    {q.topic_title.split(":")[0]}: <strong className="text-white">{q.score}/{q.total_questions}</strong>
                  </span>
                ))}
              </div>
            </div>
          ) : (
            <div className="flex flex-1 flex-col items-center justify-center rounded-xl border border-dashed border-white/15 bg-white/5 p-6 text-center">
              <p className="text-sm font-medium text-[#C2C5DA]">
                Complete your first quiz to unlock score visualizations.
              </p>
              <Link href="/quiz" className="mt-3">
                <Button variant="secondary" size="sm">
                  Take a Practice Quiz
                </Button>
              </Link>
            </div>
          )}
        </Card>
      </div>

      {/* Weak Topics & Recent Lessons */}
      <div className="grid gap-6 lg:grid-cols-2">
        <Card className="flex flex-col gap-3">
          <div className="flex items-center justify-between">
            <h2 className="flex items-center gap-2 text-base font-bold text-white">
              <AlertTriangle className="h-4 w-4 text-[#FF786B]" aria-hidden="true" />
              Topics Needing Practice
            </h2>
            <Badge variant="amber">{summary.weak_topics.length}</Badge>
          </div>

          {summary.weak_topics.length > 0 ? (
            summary.weak_topics.map((t) => (
              <div
                key={t.topic_slug}
                className="flex flex-col gap-2.5 rounded-xl border border-amber-400/25 bg-amber-500/10 p-3.5"
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="text-sm font-semibold text-white">{t.topic_title}</span>
                  <Badge variant="amber">{t.subject}</Badge>
                </div>
                <ProgressBar value={t.mastery_score} label="Mastery" tone="orange" />
                <div className="flex gap-2">
                  <Link href={`/quiz?topic=${encodeURIComponent(t.topic_slug)}&subject=${encodeURIComponent(t.subject)}`}>
                    <Button variant="outline" size="sm">
                      Practise Quiz
                    </Button>
                  </Link>
                </div>
              </div>
            ))
          ) : (
            <p className="rounded-xl border border-white/10 bg-white/5 p-4 text-sm text-[#C2C5DA]">
              No weak topics right now—great consistency!
            </p>
          )}
        </Card>

        <Card className="flex flex-col gap-3">
          <h2 className="text-base font-bold text-white">Recent Classroom Lessons</h2>
          {summary.recent_lessons.length > 0 ? (
            summary.recent_lessons.map((lesson) => (
              <div
                key={lesson.session_id}
                className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-white/10 bg-white/5 p-3"
              >
                <div>
                  <p className="text-sm font-semibold text-white">{lesson.topic_title}</p>
                  <p className="text-xs text-[#C2C5DA]">
                    {lesson.subject} • Class {lesson.class_level} • {lesson.language}
                  </p>
                </div>
                <Link
                  href={`/quiz?topic=${encodeURIComponent(lesson.topic_slug)}&subject=${encodeURIComponent(lesson.subject)}`}
                >
                  <Button variant="secondary" size="sm">
                    Take Quiz
                  </Button>
                </Link>
              </div>
            ))
          ) : (
            <p className="rounded-xl border border-white/10 bg-white/5 p-4 text-sm text-[#C2C5DA]">
              No lessons explored yet. Start a voice session in AI Classroom.
            </p>
          )}
        </Card>
      </div>

      {/* Recommended Next Lessons */}
      <section className="flex flex-col gap-4">
        <h2 className="text-xl font-bold text-white">Recommended Lessons For You</h2>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {summary.recommended_lessons.map((rec) => (
            <LessonCard
              key={rec.topic_slug}
              subject={rec.subject}
              topicSlug={rec.topic_slug}
              topicTitle={rec.topic_title}
              classLevel={rec.class_level}
              estimatedMinutes={5}
              visualComponent={rec.visual_component}
              sampleQuestion={rec.sample_question}
              subtitle={rec.reason}
            />
          ))}
        </div>
      </section>
    </motion.div>
  );
}
