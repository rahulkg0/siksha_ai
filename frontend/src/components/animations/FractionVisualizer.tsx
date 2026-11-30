"use client";

import React, { useState } from "react";
import { motion } from "framer-motion";
import { Minus, Plus } from "lucide-react";

interface Props {
  activeHighlights: string[];
  initialNumerator?: number;
  initialDenominator?: number;
  formula?: string | null;
}

export function FractionVisualizer({
  activeHighlights,
  initialNumerator = 3,
  initialDenominator = 4,
  formula,
}: Props) {
  const [denominator, setDenominator] = useState(
    Math.max(2, Math.min(8, initialDenominator))
  );
  const [numerator, setNumerator] = useState(
    Math.max(1, Math.min(denominator, initialNumerator))
  );

  const has = (id: string) => activeHighlights.includes(id);

  const updateDenominator = (next: number) => {
    const bounded = Math.max(2, Math.min(8, next));
    setDenominator(bounded);
    if (numerator > bounded) setNumerator(bounded);
  };

  return (
    <div className="flex w-full flex-col items-center gap-4">
      <div className="w-full max-w-2xl rounded-2xl border-2 border-indigo-200 bg-white p-5">
        {/* Interactive Fraction Readout */}
        <div className="mb-4 flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-4">
            <div className="flex flex-col items-center rounded-2xl border-2 border-indigo-200 bg-indigo-50 px-5 py-2">
              <span
                className={`text-2xl font-extrabold ${
                  has("numerator-box") ? "text-orange-600" : "text-indigo-950"
                }`}
              >
                {numerator}
              </span>
              <span className="my-1 h-1 w-10 rounded bg-indigo-950" />
              <span
                className={`text-2xl font-extrabold ${
                  has("denominator-box") ? "text-indigo-600" : "text-indigo-950"
                }`}
              >
                {denominator}
              </span>
            </div>
            <div className="text-sm font-semibold text-slate-700">
              <p>
                <strong className="text-orange-700">Numerator ({numerator})</strong>: selected parts
              </p>
              <p>
                <strong className="text-indigo-700">Denominator ({denominator})</strong>: total equal parts
              </p>
              <p className="mt-0.5 text-xs text-slate-600">
                Equivalent: {numerator * 2}/{denominator * 2} = {Math.round((numerator / denominator) * 100)}%
              </p>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <div className="flex items-center gap-1 rounded-xl border border-indigo-200 bg-indigo-50 p-1">
              <button
                type="button"
                aria-label="Decrease numerator"
                onClick={() => setNumerator((n) => Math.max(1, n - 1))}
                className="flex min-h-11 min-w-11 cursor-pointer items-center justify-center rounded-lg bg-white text-indigo-900 hover:bg-indigo-100"
              >
                <Minus className="h-4 w-4" />
              </button>
              <span className="px-2 text-xs font-bold">Top</span>
              <button
                type="button"
                aria-label="Increase numerator"
                onClick={() => setNumerator((n) => Math.min(denominator, n + 1))}
                className="flex min-h-11 min-w-11 cursor-pointer items-center justify-center rounded-lg bg-white text-indigo-900 hover:bg-indigo-100"
              >
                <Plus className="h-4 w-4" />
              </button>
            </div>

            <div className="flex items-center gap-1 rounded-xl border border-indigo-200 bg-indigo-50 p-1">
              <button
                type="button"
                aria-label="Decrease denominator"
                onClick={() => updateDenominator(denominator - 1)}
                className="flex min-h-11 min-w-11 cursor-pointer items-center justify-center rounded-lg bg-white text-indigo-900 hover:bg-indigo-100"
              >
                <Minus className="h-4 w-4" />
              </button>
              <span className="px-2 text-xs font-bold">Bottom</span>
              <button
                type="button"
                aria-label="Increase denominator"
                onClick={() => updateDenominator(denominator + 1)}
                className="flex min-h-11 min-w-11 cursor-pointer items-center justify-center rounded-lg bg-white text-indigo-900 hover:bg-indigo-100"
              >
                <Plus className="h-4 w-4" />
              </button>
            </div>
          </div>
        </div>

        {/* Whole Fraction Bar */}
        <p className="mb-1.5 text-xs font-bold uppercase tracking-wider text-slate-500">
          Fraction Bar ({numerator}/{denominator})
        </p>
        <div
          className={`grid gap-1.5 rounded-xl border-2 p-2 ${
            has("whole-bar") ? "border-indigo-500 bg-indigo-50/70" : "border-slate-200 bg-slate-50"
          }`}
          style={{ gridTemplateColumns: `repeat(${denominator}, minmax(0, 1fr))` }}
        >
          {Array.from({ length: denominator }).map((_, idx) => {
            const filled = idx < numerator;
            return (
              <motion.div
                key={idx}
                layout
                initial={{ scale: 0.92, opacity: 0.6 }}
                animate={{ scale: 1, opacity: 1 }}
                className={`flex h-14 items-center justify-center rounded-lg border-2 text-xs font-extrabold ${
                  filled
                    ? "border-orange-600 bg-orange-500 text-white"
                    : "border-indigo-200 bg-white text-slate-500"
                }`}
              >
                1/{denominator}
              </motion.div>
            );
          })}
        </div>

        {/* Equivalent Double Bar */}
        <p className="mb-1.5 mt-4 text-xs font-bold uppercase tracking-wider text-slate-500">
          Equivalent Split ({numerator * 2}/{denominator * 2})
        </p>
        <div
          className={`grid gap-1 rounded-xl border-2 p-2 ${
            has("equivalent-bar") ? "border-emerald-500 bg-emerald-50/60" : "border-slate-200 bg-slate-50"
          }`}
          style={{ gridTemplateColumns: `repeat(${denominator * 2}, minmax(0, 1fr))` }}
        >
          {Array.from({ length: denominator * 2 }).map((_, idx) => {
            const filled = idx < numerator * 2;
            return (
              <div
                key={idx}
                className={`h-9 rounded-md border ${
                  filled
                    ? "border-indigo-700 bg-indigo-600"
                    : "border-indigo-200 bg-white"
                }`}
              />
            );
          })}
        </div>
      </div>

      {formula ? (
        <div className="rounded-xl border border-indigo-200 bg-indigo-50 px-4 py-2 text-sm font-extrabold text-indigo-950">
          {formula}
        </div>
      ) : null}
    </div>
  );
}
