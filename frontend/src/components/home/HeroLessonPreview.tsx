"use client";

import React, { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { Pause, Play, Volume2 } from "lucide-react";
import { PhotosynthesisDiagram } from "@/components/animations/PhotosynthesisDiagram";

const PREVIEW_STEPS = [
  {
    step: 1,
    label: "Sunlight",
    highlights: ["sun", "sun-rays", "chlorophyll"],
    formula: "Chlorophyll + Sunlight",
    caption: {
      hi: "सूर्य का प्रकाश हरी पत्तियों के क्लोरोफिल पर पड़ता है।",
      en: "Sunlight hits green leaves and chlorophyll absorbs energy.",
      hinglish: "Sunlight green leaves par padti hai aur chlorophyll energy absorb karta hai.",
    },
  },
  {
    step: 2,
    label: "Roots H₂O",
    highlights: ["roots", "water-stream", "stem"],
    formula: "H₂O via Xylem",
    caption: {
      hi: "जड़ें मिट्टी से पानी सोखकर तने से पत्तियों तक भेजती हैं।",
      en: "Roots draw water from the soil upward through the stem.",
      hinglish: "Roots soil se paani soak karke stem se leaves tak pahunchati hain.",
    },
  },
  {
    step: 3,
    label: "CO₂ In",
    highlights: ["co2-in", "stomata"],
    formula: "CO₂ via Stomata",
    caption: {
      hi: "पत्तियों के सूक्ष्म रंध्र हवा से कार्बन डाइऑक्साइड अंदर लेते हैं।",
      en: "Tiny leaf stomata absorb carbon dioxide from the air.",
      hinglish: "Leaves ke chhote stomata pores hawa se CO₂ andar lete hain.",
    },
  },
  {
    step: 4,
    label: "Glucose",
    highlights: ["leaf-factory", "glucose-badge"],
    formula: "6CO₂ + 6H₂O → C₆H₁₂O₆ + 6O₂",
    caption: {
      hi: "पत्ती में पानी और CO₂ मिलकर पौधे का भोजन (ग्लूकोज़) बनाते हैं।",
      en: "Inside the leaf, water and CO₂ combine into glucose food.",
      hinglish: "Leaf ke andar paani aur CO₂ milkar glucose (food) banate hain.",
    },
  },
  {
    step: 5,
    label: "Oxygen",
    highlights: ["oxygen-out", "stomata"],
    formula: "O₂ Released!",
    caption: {
      hi: "अंत में पत्तियाँ ताज़ी ऑक्सीजन गैस हवा में छोड़ती हैं।",
      en: "Leaves release fresh oxygen into the air we breathe.",
      hinglish: "Finally leaves fresh oxygen (O₂) hawa mein release karti hain!",
    },
  },
] as const;

const WAVE_BARS = [0.45, 0.9, 0.6, 1, 0.7, 0.95, 0.5, 0.8];

export function HeroLessonPreview() {
  const [stepIdx, setStepIdx] = useState(0);
  const [playing, setPlaying] = useState(true);
  const [lang, setLang] = useState<"hi" | "hinglish" | "en">("hi");

  useEffect(() => {
    if (!playing) return;
    const timer = window.setInterval(() => {
      setStepIdx((prev) => (prev + 1) % PREVIEW_STEPS.length);
    }, 3200);
    return () => window.clearInterval(timer);
  }, [playing]);

  const current = PREVIEW_STEPS[stepIdx];

  return (
    <div className="saas-card overflow-hidden bg-white p-4 sm:p-5">
      {/* Preview Top Bar */}
      <div className="mb-3 flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-3">
        <div className="flex items-center gap-2.5">
          <span className="relative flex h-2.5 w-2.5">
            {playing ? (
              <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-[#059669] opacity-75" />
            ) : null}
            <span className="relative inline-flex h-2.5 w-2.5 rounded-full bg-[#059669]" />
          </span>
          <span className="text-xs font-semibold text-[#172554]">
            {playing ? "AI Teacher Speaking" : "Preview Paused"}
          </span>
          {/* Live Audio Waveform */}
          <div className="flex h-4 items-center gap-0.5" aria-hidden="true">
            {WAVE_BARS.map((scale, i) => (
              <motion.span
                key={i}
                className="w-0.5 rounded-full bg-[#4338CA]"
                animate={
                  playing
                    ? { height: ["4px", `${Math.round(scale * 16)}px`, "5px"] }
                    : { height: "4px" }
                }
                transition={{
                  duration: 0.75,
                  repeat: Infinity,
                  delay: i * 0.08,
                  ease: "easeInOut",
                }}
              />
            ))}
          </div>
        </div>

        <div className="flex items-center gap-1.5">
          {(["hi", "hinglish", "en"] as const).map((code) => (
            <button
              key={code}
              type="button"
              onClick={() => setLang(code)}
              className={`min-h-8 cursor-pointer rounded-md px-2 text-[11px] font-semibold transition ${
                lang === code
                  ? "bg-[#EEF2FF] text-[#4338CA]"
                  : "text-slate-500 hover:bg-[#F8FAFC]"
              }`}
            >
              {code === "hi" ? "हिन्दी" : code === "hinglish" ? "Hinglish" : "EN"}
            </button>
          ))}
          <button
            type="button"
            aria-label={playing ? "Pause lesson preview" : "Play lesson preview"}
            onClick={() => setPlaying((p) => !p)}
            className="ml-1 inline-flex h-8 w-8 cursor-pointer items-center justify-center rounded-lg border border-slate-200 bg-[#F8FAFC] text-[#172554] hover:bg-slate-100"
          >
            {playing ? <Pause className="h-3.5 w-3.5" /> : <Play className="h-3.5 w-3.5" />}
          </button>
        </div>
      </div>

      {/* Live Visual Science Illustration */}
      <div className="rounded-xl border border-slate-200 bg-[#F8FAFC] p-3">
        <PhotosynthesisDiagram
          activeHighlights={[...current.highlights]}
          stepNumber={current.step}
          formula={current.formula}
        />
      </div>

      {/* Synchronized Spoken Caption */}
      <div className="mt-3 flex items-start gap-2.5 rounded-xl bg-[#EEF2FF]/70 px-3.5 py-2.5">
        <Volume2 className="mt-0.5 h-4 w-4 shrink-0 text-[#4338CA]" aria-hidden="true" />
        <p className="text-xs font-medium text-[#172554] sm:text-sm">
          {current.caption[lang]}
        </p>
      </div>

      {/* Interactive 5-Step Animation Timeline */}
      <div className="mt-3 grid grid-cols-5 gap-1.5">
        {PREVIEW_STEPS.map((item, idx) => {
          const active = idx === stepIdx;
          return (
            <button
              key={item.step}
              type="button"
              onClick={() => {
                setStepIdx(idx);
                setPlaying(false);
              }}
              className={`cursor-pointer rounded-lg px-1.5 py-2 text-center transition ${
                active
                  ? "bg-[#4338CA] text-white shadow-xs"
                  : "bg-[#F8FAFC] text-slate-600 hover:bg-slate-100"
              }`}
            >
              <span className="block text-[10px] font-semibold opacity-80">
                0{item.step}
              </span>
              <span className="block truncate text-[11px] font-semibold">
                {item.label}
              </span>
            </button>
          );
        })}
      </div>
    </div>
  );
}
