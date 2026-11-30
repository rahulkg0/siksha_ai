"use client";

import React from "react";
import { motion } from "framer-motion";
import type { SceneActor, SceneFlow, SceneSpec } from "@/lib/types";

interface Props {
  sceneSpec: SceneSpec;
  activeHighlights: string[];
  isPlaying: boolean;
  formula?: string | null;
}

const BACKDROP_THEMES: Record<string, { bg: string; grid: string; labelColor: string }> = {
  space: { bg: "#0B1026", grid: "rgba(120, 60, 235, 0.14)", labelColor: "#FFFFFF" },
  sky: { bg: "#EFF6FF", grid: "rgba(37, 99, 235, 0.08)", labelColor: "#15172B" },
  bio: { bg: "#FDF4FF", grid: "rgba(217, 70, 168, 0.08)", labelColor: "#15172B" },
  physics: { bg: "#F8FAFC", grid: "rgba(15, 23, 42, 0.06)", labelColor: "#15172B" },
  earth: { bg: "#ECFDF5", grid: "rgba(5, 150, 105, 0.08)", labelColor: "#15172B" },
  lab: { bg: "#F5F3FF", grid: "rgba(120, 60, 235, 0.08)", labelColor: "#15172B" },
  neutral: { bg: "#FFFFFF", grid: "rgba(148, 163, 184, 0.12)", labelColor: "#15172B" },
};

function renderActorGlyph(actor: SceneActor, cx: number, cy: number, isActive: boolean, isPlaying: boolean) {
  switch (actor.kind) {
    case "sun":
      return (
        <g>
          <motion.circle
            cx={cx}
            cy={cy}
            r={isActive ? 28 : 24}
            fill={actor.color}
            animate={isPlaying && isActive ? { scale: [1, 1.09, 1] } : {}}
            transition={{ duration: 1.6, repeat: Infinity }}
          />
          <circle cx={cx} cy={cy} r={34} fill="none" stroke={actor.color} strokeWidth={2} strokeDasharray="4 4" opacity={0.55} />
        </g>
      );
    case "earth":
      return (
        <g>
          <circle cx={cx} cy={cy} r={28} fill={actor.color} stroke="#FFFFFF" strokeWidth={2.5} />
          <path d={`M ${cx - 12} ${cy - 8} Q ${cx} ${cy - 18}, ${cx + 10} ${cy - 4} Q ${cx + 4} ${cy + 12}, ${cx - 10} ${cy + 6} Z`} fill="#22C55E" opacity={0.88} />
        </g>
      );
    case "moon":
      return (
        <g>
          <circle cx={cx} cy={cy} r={20} fill="#1E293B" stroke="#94A3B8" strokeWidth={2} />
          <path d={`M ${cx} ${cy - 20} A 20 20 0 0 1 ${cx} ${cy + 20} Z`} fill={actor.color} />
        </g>
      );
    case "prism":
      return (
        <polygon
          points={`${cx},${cy - 28} ${cx - 28},${cy + 22} ${cx + 28},${cy + 22}`}
          fill={actor.color}
          fillOpacity={0.22}
          stroke={actor.color}
          strokeWidth={3}
        />
      );
    case "raindrop":
      return (
        <path
          d={`M ${cx} ${cy - 28} C ${cx + 24} ${cy - 2}, ${cx + 22} ${cy + 24}, ${cx} ${cy + 24} C ${cx - 22} ${cy + 24}, ${cx - 24} ${cy - 2}, ${cx} ${cy - 28} Z`}
          fill="#BAE6FD"
          stroke={actor.color}
          strokeWidth={3}
        />
      );
    case "fulcrum":
      return (
        <polygon
          points={`${cx},${cy - 20} ${cx - 24},${cy + 20} ${cx + 24},${cy + 20}`}
          fill={actor.color}
          stroke="#92400E"
          strokeWidth={2}
        />
      );
    case "heart_chamber":
      return (
        <g>
          <motion.rect
            x={cx - 44}
            y={cy - 24}
            width={88}
            height={48}
            rx={16}
            fill={actor.color}
            fillOpacity={isActive ? 0.94 : 0.78}
            stroke="#FFFFFF"
            strokeWidth={2.5}
            animate={isPlaying && isActive ? { scale: [1, 1.06, 1] } : {}}
            transition={{ duration: 0.9, repeat: Infinity }}
          />
        </g>
      );
    case "circle":
    case "weight":
      return (
        <motion.circle
          cx={cx}
          cy={cy}
          r={24}
          fill={actor.color}
          fillOpacity={isActive ? 0.92 : 0.78}
          stroke={isActive ? "#FFFFFF" : "rgba(255,255,255,0.6)"}
          strokeWidth={2.5}
          animate={isPlaying && isActive ? { scale: [1, 1.07, 1] } : {}}
          transition={{ duration: 1.4, repeat: Infinity }}
        />
      );
    default:
      return (
        <rect
          x={cx - 50}
          y={cy - 24}
          width={100}
          height={48}
          rx={12}
          fill={actor.color}
          fillOpacity={isActive ? 0.94 : 0.8}
          stroke={isActive ? "#15172B" : "#CBD5E1"}
          strokeWidth={isActive ? 3 : 1.5}
        />
      );
  }
}

export function DynamicSceneCanvas({ sceneSpec, activeHighlights, isPlaying, formula }: Props) {
  const theme = BACKDROP_THEMES[sceneSpec.backdrop] || BACKDROP_THEMES.neutral;
  const actorMap = new Map<string, { x: number; y: number }>();
  const width = 680;
  const height = 340;

  sceneSpec.actors.forEach((a) => {
    actorMap.set(a.id, {
      x: (a.x / 100) * width,
      y: (a.y / 100) * height,
    });
  });

  const isSpace = sceneSpec.backdrop === "space";
  const hasAnyHighlight = activeHighlights.length > 0;

  return (
    <div className="flex flex-col gap-3">
      <div className="relative overflow-hidden rounded-xl border border-slate-200 bg-white">
        <svg
          viewBox={`0 0 ${width} ${height}`}
          className="h-auto w-full select-none"
          role="img"
          aria-label={sceneSpec.formula_banner || "Interactive scientific simulation"}
        >
          <defs>
            <pattern id="scene-grid" width="28" height="28" patternUnits="userSpaceOnUse">
              <path d="M 28 0 L 0 0 0 28" fill="none" stroke={theme.grid} strokeWidth="1" />
            </pattern>
            <marker id="dyn-arrow" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto">
              <path d="M0,0 L8,4 L0,8 Z" fill="#4338CA" />
            </marker>
            <linearGradient id="vibgyor-grad" x1="0%" y1="0%" x2="100%" y2="0%">
              <stop offset="0%" stopColor="#8B5CF6" />
              <stop offset="20%" stopColor="#3B82F6" />
              <stop offset="45%" stopColor="#10B981" />
              <stop offset="70%" stopColor="#FACC15" />
              <stop offset="100%" stopColor="#EF4444" />
            </linearGradient>
          </defs>

          <rect width={width} height={height} fill={theme.bg} />
          <rect width={width} height={height} fill="url(#scene-grid)" />

          {/* Flows & Animated Particle Connectors */}
          {sceneSpec.flows.map((flow: SceneFlow) => {
            const p1 = actorMap.get(flow.from_id);
            const p2 = actorMap.get(flow.to_id);
            if (!p1 || !p2) return null;
            const active = activeHighlights.includes(flow.id);
            const mx = (p1.x + p2.x) / 2;
            const my = (p1.y + p2.y) / 2 - 22;
            const pathD = `M ${p1.x} ${p1.y} Q ${mx} ${my} ${p2.x} ${p2.y}`;
            const strokeColor = flow.style === "spectrum" ? "url(#vibgyor-grad)" : flow.color;

            return (
              <g key={flow.id} opacity={hasAnyHighlight && !active ? 0.45 : 1}>
                <path
                  d={pathD}
                  fill="none"
                  stroke={strokeColor}
                  strokeWidth={active ? 5 : flow.style === "spectrum" ? 7 : 3}
                  strokeDasharray={flow.style === "dashed" ? "6 5" : undefined}
                  markerEnd="url(#dyn-arrow)"
                />
                {isPlaying && (flow.style === "particles" || flow.style === "current" || active) ? (
                  <motion.circle
                    r={5}
                    fill={flow.color}
                    stroke="#FFFFFF"
                    strokeWidth={1.5}
                    animate={{
                      cx: [p1.x, mx, p2.x],
                      cy: [p1.y, my, p2.y],
                    }}
                    transition={{ duration: 1.7, repeat: Infinity, ease: "linear" }}
                  />
                ) : null}
                {flow.label ? (
                  <g transform={`translate(${mx}, ${my - 6})`}>
                    <rect
                      x={-54}
                      y={-11}
                      width={108}
                      height={18}
                      rx={9}
                      fill={isSpace ? "#1E293B" : "#FFFFFF"}
                      stroke={flow.color}
                      strokeWidth={1.2}
                    />
                    <text
                      x={0}
                      y={2}
                      textAnchor="middle"
                      fontSize="10"
                      fontWeight="700"
                      fill={isSpace ? "#F8FAFC" : "#15172B"}
                    >
                      {flow.label}
                    </text>
                  </g>
                ) : null}
              </g>
            );
          })}

          {/* Actors / Nodes */}
          {sceneSpec.actors.map((actor) => {
            const cx = (actor.x / 100) * width;
            const cy = (actor.y / 100) * height;
            const isActive = activeHighlights.includes(actor.id);
            const dimmed = hasAnyHighlight && !isActive;

            return (
              <g key={actor.id} opacity={dimmed ? 0.55 : 1}>
                {isActive ? (
                  <motion.circle
                    cx={cx}
                    cy={cy}
                    r={48}
                    fill={actor.color}
                    fillOpacity={0.14}
                    stroke={actor.color}
                    strokeWidth={2}
                    animate={isPlaying ? { opacity: [0.25, 0.75, 0.25] } : {}}
                    transition={{ duration: 1.5, repeat: Infinity }}
                  />
                ) : null}

                {renderActorGlyph(actor, cx, cy, isActive, isPlaying)}

                {/* Actor Label Pill below glyph for guaranteed non-overlapping legibility */}
                <g transform={`translate(${cx}, ${cy + 40})`}>
                  <rect
                    x={-62}
                    y={-13}
                    width={124}
                    height={actor.sublabel ? 32 : 20}
                    rx={8}
                    fill={isSpace ? "rgba(15,23,42,0.9)" : "#FFFFFF"}
                    stroke={isActive ? actor.color : "#CBD5E1"}
                    strokeWidth={isActive ? 2 : 1}
                  />
                  <text
                    x={0}
                    y={1}
                    textAnchor="middle"
                    fontSize="11"
                    fontWeight="700"
                    fill={isSpace ? "#FFFFFF" : "#15172B"}
                  >
                    {actor.label}
                  </text>
                  {actor.sublabel ? (
                    <text
                      x={0}
                      y={14}
                      textAnchor="middle"
                      fontSize="9.5"
                      fontWeight="500"
                      fill={isSpace ? "#CBD5E1" : "#475569"}
                    >
                      {actor.sublabel}
                    </text>
                  ) : null}
                </g>

                {actor.unit ? (
                  <g transform={`translate(${cx}, ${cy - 36})`}>
                    <rect x={-34} y={-9} width={68} height={17} rx={8} fill="#4338CA" />
                    <text x={0} y={3} textAnchor="middle" fontSize="9.5" fontWeight="700" fill="#FFFFFF">
                      {actor.unit}
                    </text>
                  </g>
                ) : null}
              </g>
            );
          })}
        </svg>
      </div>

      {(formula || sceneSpec.formula_banner) && (
        <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-indigo-200 bg-indigo-50 px-3.5 py-2 text-xs font-semibold text-indigo-950">
          <span>{sceneSpec.formula_banner || formula}</span>
          {formula ? (
            <span className="rounded-md bg-indigo-600 px-2 py-0.5 text-[11px] font-bold text-white">
              {formula}
            </span>
          ) : null}
        </div>
      )}
    </div>
  );
}
