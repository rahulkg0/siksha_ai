"use client";

import React from "react";
import { motion } from "framer-motion";

interface Props {
  activeHighlights: string[];
  stepNumber: number;
  formula?: string | null;
}

export function PhotosynthesisDiagram({ activeHighlights, stepNumber, formula }: Props) {
  const has = (id: string) => activeHighlights.includes(id);

  return (
    <div className="relative flex w-full flex-col items-center">
      <svg
        viewBox="0 0 640 380"
        className="h-auto w-full max-w-2xl rounded-2xl border-2 border-emerald-200 bg-gradient-to-b from-sky-100 via-sky-50 to-emerald-50"
        role="img"
        aria-label="Animated photosynthesis diagram showing sunlight, water from roots, carbon dioxide entering leaves, glucose formation, and oxygen release"
      >
        <title>Photosynthesis Process Diagram</title>
        <desc>
          Interactive step-by-step visualization of how green plants convert sunlight, water, and carbon dioxide into glucose and oxygen.
        </desc>

        {/* Soil Layer */}
        <rect x="0" y="295" width="640" height="85" fill="#78350F" opacity="0.88" />
        <rect x="0" y="295" width="640" height="10" fill="#15803D" opacity="0.65" />

        {/* Sun & Rays */}
        <g opacity={has("sun") || has("sun-rays") || stepNumber === 1 ? 1 : 0.55}>
          <motion.circle
            cx="95"
            cy="75"
            r="36"
            fill="#F59E0B"
            animate={has("sun") ? { scale: [1, 1.09, 1] } : { scale: 1 }}
            transition={{ duration: 1.8, repeat: Infinity }}
          />
          {[0, 1, 2].map((i) => (
            <motion.line
              key={i}
              x1={128 + i * 10}
              y1={92 + i * 8}
              x2={235 + i * 18}
              y2={145 + i * 14}
              stroke="#F59E0B"
              strokeWidth={has("sun-rays") ? "4.5" : "2.5"}
              strokeDasharray="8 6"
              animate={
                has("sun-rays")
                  ? { strokeDashoffset: [28, 0], opacity: [0.5, 1, 0.5] }
                  : { opacity: 0.45 }
              }
              transition={{ duration: 1.2, repeat: Infinity, ease: "linear" }}
            />
          ))}
          <text x="95" y="132" textAnchor="middle" className="fill-amber-900 text-xs font-bold">
            Sunlight Energy
          </text>
        </g>

        {/* Roots & Water Stream */}
        <g opacity={has("roots") || has("water-stream") ? 1 : 0.7}>
          <path
            d="M320 295 C305 322, 275 340, 245 360 M320 295 C320 330, 315 352, 312 368 M320 295 C340 324, 365 344, 395 358"
            fill="none"
            stroke={has("roots") ? "#FDE68A" : "#D97706"}
            strokeWidth={has("roots") ? "6" : "4"}
            strokeLinecap="round"
          />
          {/* Water droplets rising up stem */}
          {[0, 1, 2].map((idx) => (
            <motion.circle
              key={idx}
              cx="320"
              cy="285"
              r="5.5"
              fill="#0EA5E9"
              animate={
                has("water-stream") || has("roots")
                  ? { cy: [320, 210], opacity: [0, 1, 0] }
                  : { opacity: 0.35 }
              }
              transition={{
                duration: 1.6,
                delay: idx * 0.45,
                repeat: Infinity,
                ease: "easeOut",
              }}
            />
          ))}
          <text x="235" y="340" textAnchor="middle" className="fill-sky-200 text-xs font-bold">
            H₂O Water
          </text>
        </g>

        {/* Plant Stem */}
        <rect
          x="312"
          y="148"
          width="16"
          height="152"
          rx="8"
          fill={has("stem") ? "#16A34A" : "#15803D"}
        />

        {/* Left Leaf (CO2 intake) */}
        <g>
          <path
            d="M312 205 C255 190, 200 165, 195 195 C190 225, 250 235, 312 215 Z"
            fill={has("chlorophyll") || has("stomata") ? "#22C55E" : "#16A34A"}
            stroke={has("stomata") ? "#1E1B4B" : "#14532D"}
            strokeWidth={has("stomata") ? "3" : "2"}
          />
          {/* Stomata pores */}
          <ellipse cx="242" cy="212" rx="6" ry="3.5" fill="#FEF08A" />
          <ellipse cx="265" cy="215" rx="6" ry="3.5" fill="#FEF08A" />
        </g>

        {/* Right Main Leaf Factory */}
        <g>
          <motion.path
            d="M328 175 C385 130, 470 135, 485 172 C495 205, 415 225, 328 188 Z"
            fill={has("leaf-factory") || has("chlorophyll") ? "#22C55E" : "#16A34A"}
            stroke={has("leaf-factory") ? "#EA580C" : "#14532D"}
            strokeWidth={has("leaf-factory") ? "4" : "2"}
            animate={has("leaf-factory") ? { scale: [1, 1.03, 1] } : { scale: 1 }}
            transition={{ duration: 1.5, repeat: Infinity }}
          />
          <line x1="332" y1="181" x2="455" y2="173" stroke="#DCFCE7" strokeWidth="2.5" />
          <text x="415" y="168" textAnchor="middle" className="fill-white text-xs font-extrabold">
            Chlorophyll Leaf
          </text>
        </g>

        {/* CO2 Entering */}
        <g opacity={has("co2-in") || has("stomata") ? 1 : 0.45}>
          <motion.g
            animate={has("co2-in") ? { x: [-12, 12], opacity: [0.4, 1, 0.4] } : { x: 0 }}
            transition={{ duration: 1.5, repeat: Infinity }}
          >
            <rect x="82" y="192" width="76" height="28" rx="14" fill="#334155" />
            <text x="120" y="210" textAnchor="middle" className="fill-white text-xs font-bold">
              CO₂ In →
            </text>
          </motion.g>
        </g>

        {/* Glucose Production Badge */}
        <g opacity={has("glucose-badge") || has("leaf-factory") ? 1 : 0.45}>
          <motion.g
            animate={has("glucose-badge") ? { scale: [0.95, 1.08, 0.95] } : { scale: 1 }}
            transition={{ duration: 1.5, repeat: Infinity }}
          >
            <rect x="355" y="220" width="136" height="34" rx="12" fill="#EA580C" />
            <text x="423" y="241" textAnchor="middle" className="fill-white text-xs font-extrabold">
              Glucose (C₆H₁₂O₆)
            </text>
          </motion.g>
        </g>

        {/* Oxygen Release */}
        <g opacity={has("oxygen-out") ? 1 : 0.45}>
          {[0, 1, 2].map((i) => (
            <motion.circle
              key={i}
              cx={515 + i * 20}
              cy={150}
              r={8 - i}
              fill="#38BDF8"
              stroke="#0369A1"
              strokeWidth="2"
              animate={
                has("oxygen-out")
                  ? { cy: [165, 85], opacity: [0, 1, 0] }
                  : { opacity: 0.4 }
              }
              transition={{ duration: 1.8, delay: i * 0.35, repeat: Infinity }}
            />
          ))}
          <rect x="495" y="52" width="110" height="30" rx="15" fill="#0284C7" />
          <text x="550" y="71" textAnchor="middle" className="fill-white text-xs font-bold">
            O₂ Oxygen Out ↑
          </text>
        </g>
      </svg>

      {formula ? (
        <div className="mt-3 rounded-xl border border-indigo-200 bg-indigo-50 px-4 py-2 text-center text-sm font-extrabold text-indigo-950">
          {formula}
        </div>
      ) : null}
    </div>
  );
}
