"use client";

import React from "react";
import { motion } from "framer-motion";
import { ArrowRight, CheckCircle2, Layers } from "lucide-react";
import type { SceneSpec, VisualStep } from "@/lib/types";

interface Props {
  mode: "comparative" | "timeline" | "labelled";
  sceneSpec?: SceneSpec | null;
  steps: VisualStep[];
  activeStepIndex: number;
  activeHighlights: string[];
  formula?: string | null;
}

export function ComparativeAndTimelineView({
  mode,
  sceneSpec,
  steps,
  activeStepIndex,
  activeHighlights,
  formula,
}: Props) {
  const modeData = (sceneSpec?.mode_data || {}) as {
    left_title?: string;
    left_points?: string[];
    right_title?: string;
    right_points?: string[];
    timeline?: Array<{ id: string; phase: string; title: string; detail: string }>;
  };

  if (mode === "comparative") {
    const leftActive = activeHighlights.includes("left-card");
    const rightActive = activeHighlights.includes("right-card");
    return (
      <div className="flex flex-col gap-3">
        <div className="grid gap-3 sm:grid-cols-2">
          <motion.div
            animate={{ scale: leftActive ? 1.01 : 1 }}
            className={`rounded-2xl border-2 p-4 transition ${
              leftActive ? "border-[#783CEB] bg-violet-50 shadow-sm" : "border-slate-200 bg-white"
            }`}
          >
            <h3 className="text-sm font-bold text-[#15172B]">
              {modeData.left_title || "Concept A"}
            </h3>
            <ul className="mt-2.5 flex flex-col gap-1.5 text-xs font-medium text-slate-700">
              {(modeData.left_points || []).map((pt) => (
                <li key={pt} className="flex items-start gap-1.5">
                  <CheckCircle2 className="mt-0.5 h-3.5 w-3.5 shrink-0 text-[#2563EB]" aria-hidden="true" />
                  <span>{pt}</span>
                </li>
              ))}
            </ul>
          </motion.div>

          <motion.div
            animate={{ scale: rightActive ? 1.01 : 1 }}
            className={`rounded-2xl border-2 p-4 transition ${
              rightActive ? "border-[#D946A8] bg-pink-50 shadow-sm" : "border-slate-200 bg-white"
            }`}
          >
            <h3 className="text-sm font-bold text-[#15172B]">
              {modeData.right_title || "Concept B"}
            </h3>
            <ul className="mt-2.5 flex flex-col gap-1.5 text-xs font-medium text-slate-700">
              {(modeData.right_points || []).map((pt) => (
                <li key={pt} className="flex items-start gap-1.5">
                  <CheckCircle2 className="mt-0.5 h-3.5 w-3.5 shrink-0 text-[#D946A8]" aria-hidden="true" />
                  <span>{pt}</span>
                </li>
              ))}
            </ul>
          </motion.div>
        </div>

        {(formula || sceneSpec?.formula_banner) && (
          <div className="rounded-xl border border-indigo-200 bg-indigo-50 px-3.5 py-2 text-xs font-bold text-indigo-950">
            {sceneSpec?.formula_banner || formula}
          </div>
        )}
      </div>
    );
  }

  if (mode === "timeline") {
    const items = modeData.timeline || steps.map((s) => ({
      id: s.cue_id,
      phase: `Step ${s.step_number}`,
      title: s.title,
      detail: s.display_text,
    }));

    return (
      <div className="flex flex-col gap-3">
        <div className="flex flex-col gap-2.5">
          {items.map((item, idx) => {
            const active = idx === activeStepIndex || activeHighlights.includes(item.id);
            return (
              <div
                key={item.id}
                className={`flex items-start gap-3 rounded-xl border-2 p-3.5 transition ${
                  active ? "border-[#783CEB] bg-violet-50 shadow-sm" : "border-slate-200 bg-white"
                }`}
              >
                <span
                  className={`inline-flex h-7 min-w-16 items-center justify-center rounded-lg px-2 text-[11px] font-bold ${
                    active ? "bg-[#783CEB] text-white" : "bg-slate-100 text-slate-700"
                  }`}
                >
                  {item.phase}
                </span>
                <div>
                  <h4 className="text-xs font-bold text-[#15172B] sm:text-sm">{item.title}</h4>
                  <p className="mt-0.5 text-xs text-slate-600">{item.detail}</p>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    );
  }

  // Labelled Structured Illustration Fallback
  const actors = sceneSpec?.actors || [];
  return (
    <div className="flex flex-col gap-3">
      <div className="flex items-center gap-2 text-xs font-bold text-[#4338CA]">
        <Layers className="h-4 w-4" aria-hidden="true" />
        <span>Labelled Concept Breakdown</span>
      </div>
      <div className="grid gap-3 sm:grid-cols-3">
        {actors.map((actor, idx) => {
          const active = activeHighlights.includes(actor.id) || idx === activeStepIndex;
          return (
            <div
              key={actor.id}
              className={`relative flex flex-col gap-1.5 rounded-xl border-2 p-3.5 transition ${
                active ? "border-[#783CEB] bg-violet-50 shadow-sm" : "border-slate-200 bg-white"
              }`}
            >
              <span
                className="inline-block w-fit rounded-md px-2 py-0.5 text-[10px] font-bold text-white"
                style={{ backgroundColor: actor.color || "#2563EB" }}
              >
                {actor.label}
              </span>
              <p className="text-xs font-medium text-slate-700">{actor.sublabel}</p>
              {idx < actors.length - 1 ? (
                <ArrowRight
                  className="mt-1 hidden h-4 w-4 text-slate-400 sm:block"
                  aria-hidden="true"
                />
              ) : null}
            </div>
          );
        })}
      </div>
      {(formula || sceneSpec?.formula_banner) && (
        <div className="rounded-xl border border-indigo-200 bg-indigo-50 px-3.5 py-2 text-xs font-bold text-indigo-950">
          {sceneSpec?.formula_banner || formula}
        </div>
      )}
    </div>
  );
}
