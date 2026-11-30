"use client";

import React, { useEffect, useRef } from "react";
import lottie, { AnimationItem } from "lottie-web";

// Compact inline Lottie vector pulse badge (zero external network fetches)
const PULSE_LOTTIE_DATA = {
  v: "5.7.4",
  fr: 30,
  ip: 0,
  op: 60,
  w: 64,
  h: 64,
  nm: "pulse-orb",
  ddd: 0,
  assets: [],
  layers: [
    {
      ddd: 0,
      ind: 1,
      ty: 4,
      nm: "Orb",
      sr: 1,
      ks: {
        o: { a: 0, k: 100 },
        r: { a: 0, k: 0 },
        p: { a: 0, k: [32, 32, 0] },
        a: { a: 0, k: [0, 0, 0] },
        s: {
          a: 1,
          k: [
            { t: 0, s: [82, 82, 100], e: [108, 108, 100] },
            { t: 30, s: [108, 108, 100], e: [82, 82, 100] },
            { t: 60, s: [82, 82, 100] },
          ],
        },
      },
      shapes: [
        {
          ty: "el",
          p: { a: 0, k: [0, 0] },
          s: { a: 0, k: [38, 38] },
          nm: "Circle",
        },
        {
          ty: "fl",
          c: { a: 0, k: [0.396, 0.345, 0.961, 1] },
          o: { a: 0, k: 100 },
          nm: "Fill",
        },
      ],
      ip: 0,
      op: 60,
      st: 0,
    },
  ],
};

export function LottieAccent({ active }: { active: boolean }) {
  const hostRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    if (!hostRef.current) return;
    let anim: AnimationItem | null = null;
    try {
      anim = lottie.loadAnimation({
        container: hostRef.current,
        renderer: "svg",
        loop: true,
        autoplay: active,
        animationData: structuredClone(PULSE_LOTTIE_DATA),
      });
    } catch {
      // Safe no-op if canvas/svg unavailable in headless test environments
    }
    return () => {
      anim?.destroy();
    };
  }, [active]);

  return (
    <div
      ref={hostRef}
      className="h-7 w-7 shrink-0 overflow-hidden rounded-full bg-[#EFEDFF]"
      aria-hidden="true"
    />
  );
}
