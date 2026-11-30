"use client";

import React from "react";
import { motion, useReducedMotion } from "framer-motion";

const PARTICLES = [
  { left: "12%", top: "18%", size: 3, delay: 0.2, color: "#783CEB" },
  { left: "26%", top: "68%", size: 2.5, delay: 1.1, color: "#2563EB" },
  { left: "44%", top: "24%", size: 2, delay: 0.7, color: "#D946A8" },
  { left: "62%", top: "74%", size: 3, delay: 1.5, color: "#FF786B" },
  { left: "78%", top: "22%", size: 2.5, delay: 0.4, color: "#2563EB" },
  { left: "86%", top: "58%", size: 3, delay: 1.8, color: "#D946A8" },
  { left: "18%", top: "44%", size: 2, delay: 2.2, color: "#FFFFFF" },
  { left: "71%", top: "42%", size: 2, delay: 0.9, color: "#FFFFFF" },
];

export function AuroraBackground() {
  const prefersReduced = useReducedMotion();

  return (
    <div
      aria-hidden="true"
      className="pointer-events-none fixed inset-0 -z-10 overflow-hidden bg-[#080B1A]"
    >
      {/* Top Deep Blue Base Glow */}
      <div
        className="absolute -top-40 left-1/2 h-[540px] w-[900px] -translate-x-1/2 rounded-full opacity-55 blur-[120px]"
        style={{
          background:
            "radial-gradient(circle at 50% 45%, #142D70 0%, rgba(8, 11, 26, 0) 72%)",
        }}
      />

      {/* Animated Liquid Blob 1: Purple -> Electric Blue */}
      <motion.div
        className="absolute -left-32 top-10 h-[440px] w-[520px] rounded-full opacity-45 blur-[110px]"
        style={{
          background:
            "radial-gradient(circle at 40% 40%, #783CEB 0%, #2563EB 52%, transparent 75%)",
          willChange: "transform",
        }}
        animate={
          prefersReduced
            ? undefined
            : {
                x: [0, 60, -20, 0],
                y: [0, -35, 30, 0],
                scale: [1, 1.08, 0.96, 1],
              }
        }
        transition={{ duration: 18, repeat: Infinity, ease: "easeInOut" }}
      />

      {/* Animated Liquid Blob 2: Magenta -> Coral */}
      <motion.div
        className="absolute -right-24 top-1/4 h-[460px] w-[520px] rounded-full opacity-35 blur-[120px]"
        style={{
          background:
            "radial-gradient(circle at 55% 45%, #D946A8 0%, #FF786B 48%, transparent 74%)",
          willChange: "transform",
        }}
        animate={
          prefersReduced
            ? undefined
            : {
                x: [0, -55, 25, 0],
                y: [0, 45, -25, 0],
                scale: [1, 0.95, 1.07, 1],
              }
        }
        transition={{ duration: 22, repeat: Infinity, ease: "easeInOut" }}
      />

      {/* Bottom Deep Blue / Purple Ambient Horizon */}
      <motion.div
        className="absolute -bottom-44 left-1/3 h-[420px] w-[640px] rounded-full opacity-35 blur-[120px]"
        style={{
          background:
            "radial-gradient(circle at 50% 50%, #2563EB 0%, #783CEB 45%, transparent 75%)",
          willChange: "transform",
        }}
        animate={
          prefersReduced
            ? undefined
            : {
                x: [0, 40, -40, 0],
                y: [0, -20, 15, 0],
              }
        }
        transition={{ duration: 20, repeat: Infinity, ease: "easeInOut" }}
      />

      {/* Abstract Floating Liquid SVG Ribbons */}
      <svg
        viewBox="0 0 1440 800"
        preserveAspectRatio="none"
        className="absolute inset-0 h-full w-full opacity-[0.12]"
      >
        <defs>
          <linearGradient id="aurora-ribbon-1" x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%" stopColor="#2563EB" />
            <stop offset="45%" stopColor="#783CEB" />
            <stop offset="78%" stopColor="#D946A8" />
            <stop offset="100%" stopColor="#FF786B" />
          </linearGradient>
        </defs>
        <path
          d="M-80 260 C 260 120, 560 410, 920 230 C 1180 100, 1340 240, 1520 170"
          fill="none"
          stroke="url(#aurora-ribbon-1)"
          strokeWidth="2"
        />
        <path
          d="M-80 560 C 310 680, 620 430, 980 570 C 1220 660, 1360 510, 1520 550"
          fill="none"
          stroke="url(#aurora-ribbon-1)"
          strokeWidth="1.5"
        />
      </svg>

      {/* Subtle Glowing Particles */}
      {PARTICLES.map((p, idx) => (
        <motion.span
          key={idx}
          className="absolute rounded-full"
          style={{
            left: p.left,
            top: p.top,
            width: p.size,
            height: p.size,
            backgroundColor: p.color,
            boxShadow: `0 0 10px ${p.color}`,
          }}
          animate={
            prefersReduced
              ? { opacity: 0.45 }
              : { opacity: [0.2, 0.85, 0.2], scale: [1, 1.35, 1] }
          }
          transition={{
            duration: 4.5 + idx * 0.4,
            delay: p.delay,
            repeat: Infinity,
            ease: "easeInOut",
          }}
        />
      ))}
    </div>
  );
}
