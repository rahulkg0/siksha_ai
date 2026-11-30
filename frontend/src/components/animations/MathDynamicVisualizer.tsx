"use client";

import React, { useMemo, useState } from "react";
import * as d3 from "d3";
import { motion } from "framer-motion";

interface AlgebraStep {
  left: string;
  right: string;
  op: string;
}

interface Point2D {
  x: number;
  y: number;
}

interface Props {
  mathMode: "equivalent_fractions" | "algebra" | "geometry" | "graph";
  propsData: Record<string, unknown>;
  activeStepIndex: number;
  activeHighlights: string[];
  formula?: string | null;
}

function D3CoordinateGraph({
  equation,
  points,
  activeHighlights,
}: {
  equation: string;
  points: Point2D[];
  activeHighlights: string[];
}) {
  const [selectedPt, setSelectedPt] = useState<Point2D | null>(points[2] || points[0] || null);
  const w = 520;
  const h = 290;
  const pad = 38;

  const { xScale, yScale, linePath, xTicks, yTicks } = useMemo(() => {
    const xs = points.map((p) => p.x);
    const ys = points.map((p) => p.y);
    const xMin = Math.min(-3, ...(xs.length ? xs : [-2]));
    const xMax = Math.max(5, ...(xs.length ? xs : [4]));
    const yMin = Math.min(-4, ...(ys.length ? ys : [-3]));
    const yMax = Math.max(10, ...(ys.length ? ys : [9]));

    const xS = d3.scaleLinear().domain([xMin, xMax]).range([pad, w - pad]);
    const yS = d3.scaleLinear().domain([yMin, yMax]).range([h - pad, pad]);
    const gen = d3.line<Point2D>().x((d) => xS(d.x)).y((d) => yS(d.y));

    return {
      xScale: xS,
      yScale: yS,
      linePath: gen(points) || "",
      xTicks: xS.ticks(7),
      yTicks: yS.ticks(6),
    };
  }, [points]);

  const showPoints = activeHighlights.includes("points") || activeHighlights.includes("line") || activeHighlights.length === 0;
  const showLine = activeHighlights.includes("line") || activeHighlights.length === 0;

  return (
    <div className="flex flex-col gap-3 rounded-xl border border-indigo-200 bg-white p-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <span className="text-sm font-bold text-[#15172B]">D3 Interactive Coordinate Plot: {equation}</span>
        {selectedPt ? (
          <span className="rounded-full bg-indigo-100 px-3 py-1 text-xs font-bold text-indigo-800">
            Selected Point: ({selectedPt.x}, {selectedPt.y})
          </span>
        ) : null}
      </div>

      <svg viewBox={`0 0 ${w} ${h}`} className="h-auto w-full select-none rounded-lg bg-slate-50">
        {xTicks.map((t) => (
          <g key={`x-${t}`}>
            <line x1={xScale(t)} y1={pad} x2={xScale(t)} y2={h - pad} stroke="#E2E8F0" strokeWidth={1} />
            <text x={xScale(t)} y={h - pad + 16} textAnchor="middle" fontSize="10" fill="#475569">
              {t}
            </text>
          </g>
        ))}
        {yTicks.map((t) => (
          <g key={`y-${t}`}>
            <line x1={pad} y1={yScale(t)} x2={w - pad} y2={yScale(t)} stroke="#E2E8F0" strokeWidth={1} />
            <text x={pad - 12} y={yScale(t) + 3} textAnchor="end" fontSize="10" fill="#475569">
              {t}
            </text>
          </g>
        ))}

        {/* X and Y Main Axes */}
        <line x1={pad} y1={yScale(0)} x2={w - pad} y2={yScale(0)} stroke="#334155" strokeWidth={2} />
        <line x1={xScale(0)} y1={pad} x2={xScale(0)} y2={h - pad} stroke="#334155" strokeWidth={2} />
        <text x={w - pad + 8} y={yScale(0) + 4} fontSize="11" fontWeight="700" fill="#15172B">
          X
        </text>
        <text x={xScale(0)} y={pad - 10} textAnchor="middle" fontSize="11" fontWeight="700" fill="#15172B">
          Y
        </text>

        {showLine && linePath ? (
          <motion.path
            d={linePath}
            fill="none"
            stroke="#783CEB"
            strokeWidth={3.5}
            initial={{ pathLength: 0 }}
            animate={{ pathLength: 1 }}
            transition={{ duration: 0.9 }}
          />
        ) : null}

        {showPoints &&
          points.map((pt, idx) => {
            const isSel = selectedPt?.x === pt.x && selectedPt?.y === pt.y;
            return (
              <g
                key={idx}
                className="cursor-pointer"
                onClick={() => setSelectedPt(pt)}
              >
                <circle
                  cx={xScale(pt.x)}
                  cy={yScale(pt.y)}
                  r={isSel ? 8 : 5.5}
                  fill={isSel ? "#D946A8" : "#2563EB"}
                  stroke="#FFFFFF"
                  strokeWidth={2}
                />
                <text
                  x={xScale(pt.x)}
                  y={yScale(pt.y) - 10}
                  textAnchor="middle"
                  fontSize="10"
                  fontWeight="700"
                  fill="#1E1B4B"
                >
                  ({pt.x},{pt.y})
                </text>
              </g>
            );
          })}
      </svg>
    </div>
  );
}

export function MathDynamicVisualizer({
  mathMode,
  propsData,
  activeStepIndex,
  activeHighlights,
  formula,
}: Props) {
  const [angleA, setAngleA] = useState(60);
  const [angleB, setAngleB] = useState(65);

  if (mathMode === "graph") {
    const eq = String(propsData.equation || "y = 2x + 1");
    const pts = (Array.isArray(propsData.points) ? propsData.points : [
      { x: -1, y: -1 },
      { x: 0, y: 1 },
      { x: 1, y: 3 },
      { x: 2, y: 5 },
      { x: 3, y: 7 },
    ]) as Point2D[];
    return <D3CoordinateGraph equation={eq} points={pts} activeHighlights={activeHighlights} />;
  }

  if (mathMode === "algebra") {
    const steps = (Array.isArray(propsData.algebraSteps) ? propsData.algebraSteps : []) as AlgebraStep[];
    return (
      <div className="flex flex-col gap-3 rounded-xl border border-indigo-200 bg-white p-4">
        <div className="flex items-center justify-between">
          <span className="text-sm font-bold text-[#15172B]">
            Step-by-Step Equation Balance: {String(propsData.equation || "")}
          </span>
          <span className="rounded-md bg-emerald-600 px-2.5 py-1 text-xs font-bold text-white">
            {String(propsData.variable || "x")} = {String(propsData.solution || "?")}
          </span>
        </div>

        <div className="flex flex-col gap-2">
          {steps.map((st, idx) => {
            const isHighlighted = idx <= activeStepIndex + 1;
            const isCurrent = idx === Math.min(activeStepIndex, steps.length - 1);
            return (
              <motion.div
                key={idx}
                animate={{ opacity: isHighlighted ? 1 : 0.45, scale: isCurrent ? 1.01 : 1 }}
                className={`flex flex-wrap items-center justify-between gap-2 rounded-xl border-2 px-4 py-2.5 ${
                  isCurrent
                    ? "border-[#783CEB] bg-violet-50"
                    : "border-slate-200 bg-slate-50"
                }`}
              >
                <div className="flex items-center gap-3 font-mono text-sm font-bold text-[#15172B]">
                  <span className="rounded-lg bg-white px-3 py-1 shadow-xs">{st.left}</span>
                  <span className="text-[#783CEB]">=</span>
                  <span className="rounded-lg bg-white px-3 py-1 shadow-xs">{st.right}</span>
                </div>
                <span className="rounded-full bg-indigo-100 px-3 py-1 text-xs font-semibold text-indigo-800">
                  {st.op}
                </span>
              </motion.div>
            );
          })}
        </div>
      </div>
    );
  }

  if (mathMode === "geometry") {
    const safeB = Math.min(angleB, 160 - angleA);
    const angleC = Math.max(20, 180 - angleA - safeB);
    const apexX = 110 + (angleA - 40) * 1.4;
    const apexY = Math.max(35, 175 - safeB * 1.6);

    return (
      <div className="flex flex-col gap-3 rounded-xl border border-indigo-200 bg-white p-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <span className="text-sm font-bold text-[#15172B]">Interactive Triangle Angle Explorer</span>
          <span className="rounded-full bg-violet-100 px-3 py-1 text-xs font-bold text-violet-900">
            ∠A ({angleA}°) + ∠B ({safeB}°) + ∠C ({angleC}°) = 180°
          </span>
        </div>

        <svg viewBox="0 0 360 220" className="h-auto w-full rounded-lg bg-slate-50">
          <polygon
            points={`60,185 300,185 ${apexX},${apexY}`}
            fill="rgba(120, 60, 235, 0.14)"
            stroke="#783CEB"
            strokeWidth={3}
          />
          <circle cx={60} cy={185} r={5} fill="#2563EB" />
          <text x={44} y={205} fontSize="12" fontWeight="700" fill="#15172B">
            A ({angleA}°)
          </text>
          <circle cx={300} cy={185} r={5} fill="#D946A8" />
          <text x={265} y={205} fontSize="12" fontWeight="700" fill="#15172B">
            B ({safeB}°)
          </text>
          <circle cx={apexX} cy={apexY} r={5} fill="#059669" />
          <text x={apexX - 24} y={apexY - 12} fontSize="12" fontWeight="700" fill="#15172B">
            C ({angleC}°)
          </text>
        </svg>

        <div className="grid gap-3 sm:grid-cols-2">
          <label className="flex flex-col gap-1 text-xs font-semibold text-slate-700">
            Adjust ∠A: {angleA}°
            <input
              type="range"
              min={25}
              max={110}
              value={angleA}
              onChange={(e) => setAngleA(Number(e.target.value))}
              className="accent-[#783CEB]"
            />
          </label>
          <label className="flex flex-col gap-1 text-xs font-semibold text-slate-700">
            Adjust ∠B: {safeB}°
            <input
              type="range"
              min={25}
              max={Math.max(30, 155 - angleA)}
              value={safeB}
              onChange={(e) => setAngleB(Number(e.target.value))}
              className="accent-[#D946A8]"
            />
          </label>
        </div>
      </div>
    );
  }

  // Default: Equivalent Fractions Multi-Row Visualizer
  const num = Number(propsData.numerator || 1);
  const den = Number(propsData.denominator || 2);
  const rows = [
    { mult: 1, n: num, d: den, label: "Original", color: "#2563EB" },
    { mult: 2, n: num * 2, d: den * 2, label: "Cut ×2", color: "#783CEB" },
    { mult: 3, n: num * 3, d: den * 3, label: "Cut ×3", color: "#D946A8" },
  ];

  return (
    <div className="flex flex-col gap-3 rounded-xl border border-indigo-200 bg-white p-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <span className="text-sm font-bold text-[#15172B]">
          Equivalent Fractions: Same Shaded Size!
        </span>
        {formula ? (
          <span className="rounded-md bg-indigo-600 px-2.5 py-1 text-xs font-bold text-white">
            {formula}
          </span>
        ) : null}
      </div>

      <div className="flex flex-col gap-2.5">
        {rows.map((row, idx) => {
          const active = idx <= activeStepIndex;
          return (
            <div
              key={row.mult}
              className={`flex flex-col gap-1 rounded-xl border p-3 transition ${
                active ? "border-indigo-300 bg-indigo-50/40" : "border-slate-200 bg-slate-50 opacity-60"
              }`}
            >
              <div className="flex items-center justify-between text-xs font-bold text-[#15172B]">
                <span>{row.label}</span>
                <span>
                  {row.n}/{row.d} ({Math.round((row.n / row.d) * 100)}%)
                </span>
              </div>
              <div
                className="grid gap-1"
                style={{ gridTemplateColumns: `repeat(${row.d}, minmax(0, 1fr))` }}
              >
                {Array.from({ length: row.d }).map((_, cellIdx) => {
                  const filled = cellIdx < row.n;
                  return (
                    <motion.div
                      key={cellIdx}
                      animate={{ scale: filled && active ? 1 : 0.98 }}
                      className="h-8 rounded-md border"
                      style={{
                        backgroundColor: filled ? row.color : "#FFFFFF",
                        borderColor: filled ? row.color : "#CBD5E1",
                      }}
                    />
                  );
                })}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
