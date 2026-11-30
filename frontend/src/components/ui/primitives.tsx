"use client";

import React from "react";
import { cn } from "@/lib/utils";

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: "primary" | "accent" | "secondary" | "outline" | "ghost" | "danger";
  size?: "sm" | "md" | "lg";
}

export function Button({
  variant = "primary",
  size = "md",
  className,
  type = "button",
  ...props
}: ButtonProps) {
  const variants = {
    primary:
      "bg-gradient-to-r from-[#783CEB] to-[#2563EB] text-white shadow-[0_8px_22px_-6px_rgba(120,60,235,0.55)] hover:brightness-110 active:scale-[0.99]",
    accent:
      "bg-gradient-to-r from-[#D946A8] to-[#FF786B] text-white shadow-[0_8px_22px_-6px_rgba(217,70,168,0.5)] hover:brightness-110 active:scale-[0.99]",
    secondary:
      "border border-[#783CEB]/40 bg-[#783CEB]/20 text-white hover:bg-[#783CEB]/30 active:scale-[0.99]",
    outline:
      "border border-white/15 bg-white/5 text-white hover:border-white/30 hover:bg-white/10",
    ghost: "bg-transparent text-[#C2C5DA] hover:bg-white/10 hover:text-white",
    danger: "bg-red-600 text-white shadow-xs hover:bg-red-700",
  };
  const sizes = {
    sm: "min-h-10 px-3.5 py-2 text-xs sm:text-sm rounded-lg",
    md: "min-h-11 px-4.5 py-2.5 text-sm rounded-xl",
    lg: "min-h-12 px-6 py-3 text-sm sm:text-base rounded-xl",
  };

  return (
    <button
      type={type}
      className={cn(
        "font-display inline-flex cursor-pointer items-center justify-center gap-2 font-semibold tracking-tight transition-all duration-150 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#783CEB] focus-visible:ring-offset-2 focus-visible:ring-offset-[#080B1A] disabled:cursor-not-allowed disabled:opacity-50",
        variants[variant],
        sizes[size],
        className
      )}
      {...props}
    />
  );
}

export function Card({
  className,
  ...props
}: React.HTMLAttributes<HTMLDivElement>) {
  return <div className={cn("aurora-glass p-5 sm:p-6", className)} {...props} />;
}

export function Badge({
  variant = "indigo",
  className,
  ...props
}: React.HTMLAttributes<HTMLSpanElement> & {
  variant?: "indigo" | "orange" | "green" | "amber" | "slate";
}) {
  const variants = {
    indigo: "bg-[#783CEB]/20 text-[#DDD6FE] border-[#783CEB]/40",
    orange: "bg-[#FF786B]/15 text-[#FFB4AC] border-[#FF786B]/35",
    green: "bg-emerald-500/15 text-emerald-300 border-emerald-400/30",
    amber: "bg-amber-500/15 text-amber-200 border-amber-400/30",
    slate: "bg-white/8 text-[#C2C5DA] border-white/15",
  };

  return (
    <span
      className={cn(
        "font-mono-label inline-flex items-center gap-1.5 rounded-md border px-2.5 py-1 text-[10px] leading-none",
        variants[variant],
        className
      )}
      {...props}
    />
  );
}

export function ProgressBar({
  value,
  label,
  tone = "indigo",
}: {
  value: number;
  label?: string;
  tone?: "indigo" | "green" | "orange";
}) {
  const clamped = Math.max(0, Math.min(100, value));
  const fillGradient =
    tone === "green"
      ? "bg-gradient-to-r from-[#2563EB] to-emerald-400"
      : tone === "orange"
        ? "bg-gradient-to-r from-[#D946A8] to-[#FF786B]"
        : "bg-gradient-to-r from-[#783CEB] via-[#2563EB] to-[#D946A8]";

  return (
    <div className="w-full">
      {label ? (
        <div className="mb-1.5 flex items-center justify-between text-xs font-medium text-[#C2C5DA]">
          <span>{label}</span>
          <span className="font-mono-label text-[11px] text-white">
            {Math.round(clamped)}%
          </span>
        </div>
      ) : null}
      <div
        className="h-2 w-full overflow-hidden rounded-full bg-white/10"
        role="progressbar"
        aria-valuenow={Math.round(clamped)}
        aria-valuemin={0}
        aria-valuemax={100}
      >
        <div
          className={cn("h-full rounded-full transition-all duration-300", fillGradient)}
          style={{ width: `${clamped}%` }}
        />
      </div>
    </div>
  );
}

export function Skeleton({ className }: { className?: string }) {
  return (
    <div
      className={cn("animate-pulse rounded-lg bg-white/10", className)}
      aria-hidden="true"
    />
  );
}
