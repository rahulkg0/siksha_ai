"use client";

import React from "react";
import { motion } from "framer-motion";

interface Props {
  activeHighlights: string[];
  formula?: string | null;
}

export function WaterCycleDiagram({ activeHighlights, formula }: Props) {
  const has = (id: string) => activeHighlights.includes(id);

  return (
    <div className="flex w-full flex-col items-center">
      <svg
        viewBox="0 0 640 360"
        className="h-auto w-full max-w-2xl rounded-2xl border-2 border-sky-200 bg-gradient-to-b from-sky-200 via-sky-50 to-blue-100"
        role="img"
        aria-label="Animated water cycle showing evaporation, condensation into clouds, precipitation as rain, and river collection"
      >
        <title>Water Cycle Diagram</title>

        {/* Mountains & Land */}
        <polygon points="0,280 95,140 215,280" fill="#64748B" />
        <polygon points="95,140 130,192 65,192" fill="#F8FAFC" />
        <rect x="0" y="275" width="320" height="85" fill="#16A34A" opacity="0.82" />

        {/* Ocean */}
        <rect
          x="290"
          y="270"
          width="350"
          height="90"
          fill={has("ocean") ? "#0284C7" : "#0EA5E9"}
        />
        <text x="480" y="325" textAnchor="middle" className="fill-white text-sm font-extrabold">
          Ocean & Lakes
        </text>

        {/* Sun */}
        <motion.circle
          cx="545"
          cy="70"
          r="35"
          fill="#F59E0B"
          animate={has("sun") ? { scale: [1, 1.1, 1] } : { scale: 1 }}
          transition={{ duration: 1.6, repeat: Infinity }}
        />

        {/* Evaporation Rising Arrows */}
        <g opacity={has("evaporation-arrows") ? 1 : 0.45}>
          {[430, 480, 530].map((x, idx) => (
            <motion.path
              key={x}
              d={`M${x} 260 Q${x - 10} 225 ${x} 190 T${x} 135`}
              fill="none"
              stroke="#EA580C"
              strokeWidth="4"
              strokeDasharray="7 5"
              animate={
                has("evaporation-arrows")
                  ? { strokeDashoffset: [24, 0], opacity: [0.4, 1, 0.4] }
                  : { opacity: 0.4 }
              }
              transition={{ duration: 1.3, delay: idx * 0.25, repeat: Infinity }}
            />
          ))}
          <text x="480" y="198" textAnchor="middle" className="fill-orange-800 text-xs font-extrabold">
            Evaporation ↑
          </text>
        </g>

        {/* Clouds & Condensation */}
        <g opacity={has("clouds") || has("condensation-droplets") ? 1 : 0.65}>
          <motion.g
            animate={
              has("clouds") || has("condensation-droplets")
                ? { x: [0, -10, 0] }
                : { x: 0 }
            }
            transition={{ duration: 3, repeat: Infinity }}
          >
            <ellipse cx="220" cy="82" rx="68" ry="28" fill="#FFFFFF" stroke="#94A3B8" strokeWidth="2" />
            <ellipse cx="265" cy="75" rx="52" ry="25" fill="#F1F5F9" stroke="#94A3B8" strokeWidth="2" />
            <ellipse cx="175" cy="88" rx="44" ry="22" fill="#F8FAFC" stroke="#94A3B8" strokeWidth="2" />
            <text x="225" y="88" textAnchor="middle" className="fill-slate-800 text-xs font-extrabold">
              Condensation (Clouds)
            </text>
          </motion.g>
        </g>

        {/* Raindrops (Precipitation) */}
        <g opacity={has("raindrops") ? 1 : 0.35}>
          {[160, 195, 230, 265].map((x, idx) => (
            <motion.line
              key={x}
              x1={x}
              y1="115"
              x2={x - 8}
              y2="140"
              stroke="#0284C7"
              strokeWidth="4"
              strokeLinecap="round"
              animate={
                has("raindrops")
                  ? { y: [0, 115], opacity: [0, 1, 0] }
                  : { opacity: 0.3 }
              }
              transition={{ duration: 1.2, delay: idx * 0.2, repeat: Infinity }}
            />
          ))}
          <text x="145" y="168" textAnchor="middle" className="fill-sky-900 text-xs font-extrabold">
            Precipitation (Rain)
          </text>
        </g>

        {/* River Collection Flow */}
        <g opacity={has("river-flow") ? 1 : 0.6}>
          <motion.path
            d="M125 275 Q205 268 295 288"
            fill="none"
            stroke="#0284C7"
            strokeWidth="10"
            strokeLinecap="round"
            animate={has("river-flow") ? { opacity: [0.6, 1, 0.6] } : { opacity: 0.6 }}
            transition={{ duration: 1.4, repeat: Infinity }}
          />
          <text x="195" y="315" textAnchor="middle" className="fill-white text-xs font-extrabold">
            Collection (Rivers → Ocean)
          </text>
        </g>
      </svg>

      {formula ? (
        <div className="mt-3 rounded-xl border border-sky-200 bg-sky-50 px-4 py-2 text-sm font-extrabold text-sky-950">
          {formula}
        </div>
      ) : null}
    </div>
  );
}
