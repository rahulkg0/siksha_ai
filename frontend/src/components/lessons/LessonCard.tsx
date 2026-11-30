"use client";

import React from "react";
import Link from "next/link";
import {
  ArrowRight,
  BookOpen,
  Calculator,
  Clock,
  FlaskConical,
  Globe2,
} from "lucide-react";
import { Badge, Button } from "@/components/ui/primitives";

export interface LessonCardProps {
  subject: string;
  topicSlug: string;
  topicTitle: string;
  classLevel: number;
  estimatedMinutes?: number;
  visualComponent: string;
  sampleQuestion: string;
  subtitle?: string;
}

function SubjectIcon({ subject }: { subject: string }) {
  switch (subject) {
    case "Science":
      return <FlaskConical className="h-4 w-4 text-[#059669]" aria-hidden="true" />;
    case "Mathematics":
      return <Calculator className="h-4 w-4 text-[#4338CA]" aria-hidden="true" />;
    case "Social Science":
      return <Globe2 className="h-4 w-4 text-[#F97316]" aria-hidden="true" />;
    default:
      return <BookOpen className="h-4 w-4 text-[#4338CA]" aria-hidden="true" />;
  }
}

function MiniVisualPreview({ visualComponent }: { visualComponent: string }) {
  switch (visualComponent) {
    case "photosynthesis":
      return (
        <svg viewBox="0 0 220 96" className="h-24 w-full" aria-hidden="true">
          <rect width="220" height="96" rx="10" fill="#F0FDF4" />
          <circle cx="36" cy="26" r="13" fill="#F59E0B" />
          <line x1="52" y1="34" x2="92" y2="52" stroke="#F59E0B" strokeWidth="2.5" strokeDasharray="4 3" />
          <rect x="107" y="42" width="6" height="44" rx="3" fill="#15803D" />
          <path d="M113 54 C138 36, 172 42, 172 56 C172 70, 140 74, 113 60 Z" fill="#22C55E" />
          <circle cx="182" cy="30" r="5" fill="#38BDF8" />
          <circle cx="195" cy="22" r="4" fill="#38BDF8" />
          <rect x="0" y="82" width="220" height="14" rx="4" fill="#92400E" opacity="0.75" />
        </svg>
      );
    case "fraction_visualizer":
      return (
        <svg viewBox="0 0 220 96" className="h-24 w-full" aria-hidden="true">
          <rect width="220" height="96" rx="10" fill="#EEF2FF" />
          {[0, 1, 2, 3].map((i) => (
            <rect
              key={i}
              x={22 + i * 46}
              y="26"
              width="40"
              height="26"
              rx="6"
              fill={i < 3 ? "#F97316" : "#FFFFFF"}
              stroke="#C7D2FE"
              strokeWidth="1.5"
            />
          ))}
          <text x="110" y="74" textAnchor="middle" className="fill-[#172554] text-xs font-bold">
            3/4 = 6/8 (75%)
          </text>
        </svg>
      );
    case "water_cycle":
      return (
        <svg viewBox="0 0 220 96" className="h-24 w-full" aria-hidden="true">
          <rect width="220" height="96" rx="10" fill="#F0F9FF" />
          <circle cx="184" cy="24" r="11" fill="#F59E0B" />
          <ellipse cx="82" cy="28" rx="32" ry="12" fill="#FFFFFF" stroke="#94A3B8" strokeWidth="1.5" />
          <line x1="72" y1="44" x2="68" y2="62" stroke="#0284C7" strokeWidth="2.5" strokeLinecap="round" />
          <line x1="88" y1="44" x2="84" y2="62" stroke="#0284C7" strokeWidth="2.5" strokeLinecap="round" />
          <rect x="108" y="68" width="112" height="28" rx="4" fill="#0EA5E9" />
          <path d="M168 64 V44" stroke="#F97316" strokeWidth="2.5" strokeDasharray="3 3" />
        </svg>
      );
    case "electric_circuit":
      return (
        <svg viewBox="0 0 220 96" className="h-24 w-full" aria-hidden="true">
          <rect width="220" height="96" rx="10" fill="#0F172A" />
          <rect x="34" y="22" width="152" height="52" rx="6" fill="none" stroke="#F59E0B" strokeWidth="3" />
          <rect x="24" y="38" width="20" height="20" rx="4" fill="#334155" stroke="#38BDF8" strokeWidth="1.5" />
          <circle cx="186" cy="48" r="12" fill="#FACC15" />
          <circle cx="110" cy="22" r="4" fill="#38BDF8" />
        </svg>
      );
    case "solar_system_3d":
      return (
        <svg viewBox="0 0 220 96" className="h-24 w-full" aria-hidden="true">
          <rect width="220" height="96" rx="10" fill="#090D24" />
          <circle cx="48" cy="48" r="14" fill="#F59E0B" />
          <ellipse cx="48" cy="48" rx="42" ry="20" fill="none" stroke="#334155" strokeWidth="1.2" />
          <ellipse cx="48" cy="48" rx="74" ry="30" fill="none" stroke="#334155" strokeWidth="1.2" />
          <ellipse cx="48" cy="48" rx="112" ry="38" fill="none" stroke="#334155" strokeWidth="1.2" />
          <circle cx="122" cy="48" r="6" fill="#38BDF8" />
          <circle cx="160" cy="48" r="9" fill="#D97706" />
        </svg>
      );
    default:
      return (
        <svg viewBox="0 0 220 96" className="h-24 w-full" aria-hidden="true">
          <rect width="220" height="96" rx="10" fill="#F8FAFC" />
          <rect x="16" y="28" width="56" height="36" rx="8" fill="#FFF7ED" stroke="#FDBA74" />
          <rect x="82" y="28" width="56" height="36" rx="8" fill="#EEF2FF" stroke="#A5B4FC" />
          <rect x="148" y="28" width="56" height="36" rx="8" fill="#ECFDF5" stroke="#6EE7B7" />
          <text x="44" y="50" textAnchor="middle" className="fill-[#172554] text-[10px] font-bold">Subject</text>
          <text x="110" y="50" textAnchor="middle" className="fill-[#4338CA] text-[10px] font-bold">Verb</text>
          <text x="176" y="50" textAnchor="middle" className="fill-[#059669] text-[10px] font-bold">Object</text>
        </svg>
      );
  }
}

export function LessonCard({
  subject,
  topicTitle,
  classLevel,
  estimatedMinutes = 5,
  visualComponent,
  sampleQuestion,
  subtitle,
}: LessonCardProps) {
  return (
    <article className="aurora-glass flex h-full flex-col justify-between p-4 transition-all duration-150 hover:-translate-y-0.5 hover:border-[#783CEB]/50">
      <div>
        <div className="mb-3 overflow-hidden rounded-xl border border-white/15 bg-white">
          <MiniVisualPreview visualComponent={visualComponent} />
        </div>

        <div className="flex flex-wrap items-center justify-between gap-2">
          <span className="inline-flex items-center gap-1.5 text-xs font-semibold text-[#C2C5DA]">
            <SubjectIcon subject={subject} />
            {subject}
          </span>
          <div className="flex items-center gap-1.5">
            <Badge variant="indigo">Class {classLevel}</Badge>
            <span className="inline-flex items-center gap-1 text-[11px] font-medium text-[#C2C5DA]">
              <Clock className="h-3 w-3" aria-hidden="true" />
              {estimatedMinutes} min
            </span>
          </div>
        </div>

        <h3 className="mt-2.5 text-base font-bold leading-snug text-white">
          {topicTitle}
        </h3>
        {subtitle ? (
          <p className="mt-1 line-clamp-2 text-xs font-medium text-[#C2C5DA]">
            {subtitle}
          </p>
        ) : null}
      </div>

      <Link
        href={`/classroom?q=${encodeURIComponent(sampleQuestion)}`}
        className="mt-4 block"
      >
        <Button variant="secondary" size="sm" className="w-full justify-between">
          <span>Start lesson</span>
          <ArrowRight className="h-4 w-4" aria-hidden="true" />
        </Button>
      </Link>
    </article>
  );
}
