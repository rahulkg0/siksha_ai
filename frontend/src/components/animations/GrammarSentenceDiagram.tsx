"use client";

import React, { useState } from "react";
import { motion } from "framer-motion";

interface Props {
  activeHighlights: string[];
  formula?: string | null;
}

const TENSES = {
  past: { label: "Past Tense", verb: "read (yesterday)", badge: "Action completed" },
  present: { label: "Present Tense", verb: "reads (now)", badge: "Happening / habit" },
  future: { label: "Future Tense", verb: "will read (tomorrow)", badge: "Yet to happen" },
} as const;

export function GrammarSentenceDiagram({ activeHighlights, formula }: Props) {
  const [tense, setTense] = useState<keyof typeof TENSES>("present");
  const has = (id: string) => activeHighlights.includes(id);

  return (
    <div className="flex w-full flex-col items-center gap-4">
      <div className="w-full max-w-2xl rounded-2xl border-2 border-indigo-200 bg-white p-5">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
          <span className="text-xs font-extrabold uppercase tracking-wider text-indigo-700">
            Interactive Tense Switcher
          </span>
          <div className="flex flex-wrap gap-2">
            {(Object.keys(TENSES) as Array<keyof typeof TENSES>).map((key) => (
              <button
                key={key}
                type="button"
                onClick={() => setTense(key)}
                className={`min-h-11 cursor-pointer rounded-xl px-3.5 py-2 text-xs font-extrabold transition ${
                  tense === key
                    ? "bg-indigo-600 text-white"
                    : "border border-indigo-200 bg-indigo-50 text-indigo-900 hover:bg-indigo-100"
                }`}
              >
                {TENSES[key].label}
              </button>
            ))}
          </div>
        </div>

        <div className="grid gap-3 sm:grid-cols-3">
          <motion.div
            animate={has("subject-block") ? { scale: [1, 1.03, 1] } : { scale: 1 }}
            transition={{ duration: 1.4, repeat: Infinity }}
            className={`rounded-2xl border-2 p-4 text-center ${
              has("subject-block")
                ? "border-orange-500 bg-orange-50"
                : "border-indigo-200 bg-indigo-50/50"
            }`}
          >
            <span className="block text-xs font-extrabold uppercase text-orange-700">
              Subject (Who)
            </span>
            <span className="mt-1 block text-xl font-extrabold text-indigo-950">Aarav</span>
          </motion.div>

          <motion.div
            animate={has("verb-block") || has("tense-switcher") ? { scale: [1, 1.03, 1] } : { scale: 1 }}
            transition={{ duration: 1.4, repeat: Infinity }}
            className={`rounded-2xl border-2 p-4 text-center ${
              has("verb-block") || has("tense-switcher")
                ? "border-indigo-600 bg-indigo-50"
                : "border-indigo-200 bg-indigo-50/50"
            }`}
          >
            <span className="block text-xs font-extrabold uppercase text-indigo-700">
              Verb (Action + Tense)
            </span>
            <span className="mt-1 block text-lg font-extrabold text-indigo-950">
              {TENSES[tense].verb}
            </span>
            <span className="mt-1 inline-block rounded-full bg-white px-2.5 py-0.5 text-[11px] font-bold text-slate-600">
              {TENSES[tense].badge}
            </span>
          </motion.div>

          <motion.div
            animate={has("object-block") ? { scale: [1, 1.03, 1] } : { scale: 1 }}
            transition={{ duration: 1.4, repeat: Infinity }}
            className={`rounded-2xl border-2 p-4 text-center ${
              has("object-block")
                ? "border-emerald-500 bg-emerald-50"
                : "border-indigo-200 bg-indigo-50/50"
            }`}
          >
            <span className="block text-xs font-extrabold uppercase text-emerald-700">
              Object (What)
            </span>
            <span className="mt-1 block text-lg font-extrabold text-indigo-950">
              a science book.
            </span>
          </motion.div>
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
