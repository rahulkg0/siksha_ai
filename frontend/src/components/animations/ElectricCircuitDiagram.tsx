"use client";

import React, { useState } from "react";
import { motion } from "framer-motion";
import { Power } from "lucide-react";

interface Props {
  activeHighlights: string[];
  initialClosed?: boolean;
  formula?: string | null;
}

export function ElectricCircuitDiagram({
  activeHighlights,
  initialClosed = true,
  formula,
}: Props) {
  const [closed, setClosed] = useState(initialClosed);
  const has = (id: string) => activeHighlights.includes(id);

  return (
    <div className="flex w-full flex-col items-center gap-3">
      <div className="flex w-full max-w-2xl items-center justify-between rounded-xl border border-indigo-200 bg-indigo-50 px-4 py-2">
        <span className="text-sm font-bold text-indigo-950">
          Circuit Status: {closed ? "CLOSED (Current Flowing)" : "OPEN (Current Stopped)"}
        </span>
        <button
          type="button"
          onClick={() => setClosed((c) => !c)}
          className={`inline-flex min-h-11 cursor-pointer items-center gap-2 rounded-xl px-4 py-2 text-xs font-extrabold text-white transition ${
            closed ? "bg-emerald-600 hover:bg-emerald-700" : "bg-slate-600 hover:bg-slate-700"
          }`}
        >
          <Power className="h-4 w-4" aria-hidden="true" />
          {closed ? "Switch: ON (Close)" : "Switch: OFF (Open)"}
        </button>
      </div>

      <svg
        viewBox="0 0 600 300"
        className="h-auto w-full max-w-2xl rounded-2xl border-2 border-indigo-200 bg-slate-950"
        role="img"
        aria-label="Interactive electric circuit diagram with battery, switch, wires, and glowing bulb"
      >
        <title>Interactive Electric Circuit</title>

        {/* Conducting Wire Loop */}
        <path
          d="M120 90 H245 M340 90 H480 V220 H120 V90"
          fill="none"
          stroke={has("wires") ? "#38BDF8" : "#F59E0B"}
          strokeWidth="6"
          strokeLinejoin="round"
        />

        {/* Switch Blade */}
        <g onClick={() => setClosed((c) => !c)} className="cursor-pointer">
          <circle cx="245" cy="90" r="7" fill="#E2E8F0" />
          <circle cx="340" cy="90" r="7" fill="#E2E8F0" />
          <motion.line
            x1="245"
            y1="90"
            x2={closed ? "340" : "325"}
            y2={closed ? "90" : "46"}
            stroke={has("switch") ? "#22C55E" : "#F8FAFC"}
            strokeWidth="6"
            strokeLinecap="round"
            transition={{ duration: 0.2 }}
          />
          <text x="292" y="34" textAnchor="middle" className="fill-slate-200 text-xs font-bold">
            Switch ({closed ? "Closed" : "Open"})
          </text>
        </g>

        {/* Battery */}
        <g>
          <rect
            x="92"
            y="125"
            width="56"
            height="68"
            rx="10"
            fill="#1E293B"
            stroke={has("battery") ? "#38BDF8" : "#94A3B8"}
            strokeWidth={has("battery") ? "4" : "2"}
          />
          <text x="120" y="150" textAnchor="middle" className="fill-amber-400 text-sm font-extrabold">
            + 9V -
          </text>
          <text x="120" y="176" textAnchor="middle" className="fill-slate-300 text-xs font-bold">
            Battery
          </text>
        </g>

        {/* Bulb */}
        <g>
          {closed ? (
            <motion.circle
              cx="480"
              cy="155"
              r="42"
              fill="#FDE047"
              opacity="0.32"
              animate={{ scale: [0.95, 1.15, 0.95] }}
              transition={{ duration: 1.2, repeat: Infinity }}
            />
          ) : null}
          <circle
            cx="480"
            cy="155"
            r="26"
            fill={closed ? "#FACC15" : "#334155"}
            stroke={has("bulb") ? "#FFFFFF" : "#CBD5E1"}
            strokeWidth="3"
          />
          <text x="480" y="203" textAnchor="middle" className="fill-slate-200 text-xs font-bold">
            {closed ? "Bulb ON!" : "Bulb OFF"}
          </text>
        </g>

        {/* Animated Electron Flow Dots */}
        {closed ? (
          <g>
            {[0, 1, 2, 3].map((i) => (
              <motion.circle
                key={i}
                r="5"
                fill="#38BDF8"
                animate={{
                  cx: [120, 480, 480, 120, 120],
                  cy: [90, 90, 220, 220, 90],
                }}
                transition={{
                  duration: 3.2,
                  delay: i * 0.8,
                  repeat: Infinity,
                  ease: "linear",
                }}
              />
            ))}
          </g>
        ) : null}
      </svg>

      {formula ? (
        <div className="rounded-xl border border-indigo-200 bg-indigo-50 px-4 py-2 text-sm font-extrabold text-indigo-950">
          {formula}
        </div>
      ) : null}
    </div>
  );
}
