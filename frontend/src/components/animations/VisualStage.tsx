"use client";

import React from "react";
import dynamic from "next/dynamic";
import {
  Gauge,
  Languages,
  Pause,
  Play,
  RefreshCw,
  Repeat1,
  RotateCcw,
  SkipForward,
} from "lucide-react";
import type { LanguageCode, VisualPlan } from "@/lib/types";
import { Badge, Button, Card } from "@/components/ui/primitives";
import { PhotosynthesisDiagram } from "./PhotosynthesisDiagram";
import { FractionVisualizer } from "./FractionVisualizer";
import { WaterCycleDiagram } from "./WaterCycleDiagram";
import { ElectricCircuitDiagram } from "./ElectricCircuitDiagram";
import { GrammarSentenceDiagram } from "./GrammarSentenceDiagram";
import { DynamicSceneCanvas } from "./DynamicSceneCanvas";
import { MathDynamicVisualizer } from "./MathDynamicVisualizer";
import { ComparativeAndTimelineView } from "./ComparativeAndTimelineView";
import { LottieAccent } from "./LottieAccent";

const SolarSystem3D = dynamic(
  () => import("./SolarSystem3D").then((m) => m.SolarSystem3D),
  {
    ssr: false,
    loading: () => (
      <div className="flex h-80 w-full items-center justify-center rounded-xl border border-slate-200 bg-slate-900 text-sm font-semibold text-indigo-200">
        Loading 3D Solar System...
      </div>
    ),
  }
);

const ThreeSceneStage = dynamic(
  () => import("./ThreeSceneStage").then((m) => m.ThreeSceneStage),
  {
    ssr: false,
    loading: () => (
      <div className="flex h-80 w-full items-center justify-center rounded-xl border border-slate-200 bg-slate-900 text-sm font-semibold text-indigo-200">
        Loading 3D Scientific Simulation...
      </div>
    ),
  }
);

interface VisualStageProps {
  plan: VisualPlan;
  activeStepIndex: number;
  isPlaying: boolean;
  speechRate: number;
  language: LanguageCode;
  onSelectStep: (idx: number) => void;
  onTogglePlay: () => void;
  onReplay: () => void;
  onReplayStep?: () => void;
  onNextStep?: () => void;
  onSlowDown: () => void;
  onExplainAgain: () => void;
  onChangeLanguage: (lang: LanguageCode) => void;
}

export function VisualStage({
  plan,
  activeStepIndex,
  isPlaying,
  speechRate,
  language,
  onSelectStep,
  onTogglePlay,
  onReplay,
  onReplayStep,
  onNextStep,
  onSlowDown,
  onExplainAgain,
  onChangeLanguage,
}: VisualStageProps) {
  const currentStep = plan.steps[activeStepIndex] ?? plan.steps[0];
  const highlights = currentStep?.highlight_ids ?? [];
  const isSlow = speechRate <= 0.8;

  const renderVisual = () => {
    switch (plan.component) {
      case "photosynthesis":
        return (
          <PhotosynthesisDiagram
            activeHighlights={highlights}
            stepNumber={currentStep.step_number}
            formula={currentStep.formula_or_key_term}
          />
        );
      case "fraction_visualizer":
        return (
          <FractionVisualizer
            activeHighlights={highlights}
            initialNumerator={Number(plan.props?.numerator ?? 3)}
            initialDenominator={Number(plan.props?.denominator ?? 4)}
            formula={currentStep.formula_or_key_term}
          />
        );
      case "water_cycle":
        return (
          <WaterCycleDiagram
            activeHighlights={highlights}
            formula={currentStep.formula_or_key_term}
          />
        );
      case "electric_circuit":
        return (
          <ElectricCircuitDiagram
            activeHighlights={highlights}
            initialClosed={Boolean(plan.props?.initialClosed ?? true)}
            formula={currentStep.formula_or_key_term}
          />
        );
      case "grammar_sentence":
        return (
          <GrammarSentenceDiagram
            activeHighlights={highlights}
            formula={currentStep.formula_or_key_term}
          />
        );
      case "solar_system_3d":
        return (
          <SolarSystem3D
            activeHighlights={highlights}
            isPlaying={isPlaying}
            formula={currentStep.formula_or_key_term}
          />
        );
      case "threejs_scene":
        return (
          <ThreeSceneStage
            sceneMode={
              (plan.props?.sceneMode as "moon_phases" | "gravity_orbit" | "solar_system") ||
              "moon_phases"
            }
            activeHighlights={highlights}
            activeStepIndex={activeStepIndex}
            isPlaying={isPlaying}
            formula={currentStep.formula_or_key_term}
          />
        );
      case "math_dynamic":
        return (
          <MathDynamicVisualizer
            mathMode={
              (plan.props?.mathMode as "equivalent_fractions" | "algebra" | "geometry" | "graph") ||
              "equivalent_fractions"
            }
            propsData={plan.props || {}}
            activeStepIndex={activeStepIndex}
            activeHighlights={highlights}
            formula={currentStep.formula_or_key_term}
          />
        );
      case "dynamic_scene":
        return plan.scene_spec ? (
          <DynamicSceneCanvas
            sceneSpec={plan.scene_spec}
            activeHighlights={highlights}
            isPlaying={isPlaying}
            formula={currentStep.formula_or_key_term}
          />
        ) : (
          <ComparativeAndTimelineView
            mode="labelled"
            sceneSpec={plan.scene_spec}
            steps={plan.steps}
            activeStepIndex={activeStepIndex}
            activeHighlights={highlights}
            formula={currentStep.formula_or_key_term}
          />
        );
      case "comparative_board":
        return (
          <ComparativeAndTimelineView
            mode="comparative"
            sceneSpec={plan.scene_spec}
            steps={plan.steps}
            activeStepIndex={activeStepIndex}
            activeHighlights={highlights}
            formula={currentStep.formula_or_key_term}
          />
        );
      case "timeline_map":
        return (
          <ComparativeAndTimelineView
            mode="timeline"
            sceneSpec={plan.scene_spec}
            steps={plan.steps}
            activeStepIndex={activeStepIndex}
            activeHighlights={highlights}
            formula={currentStep.formula_or_key_term}
          />
        );
      case "labelled_illustration":
      default:
        return (
          <ComparativeAndTimelineView
            mode="labelled"
            sceneSpec={plan.scene_spec}
            steps={plan.steps}
            activeStepIndex={activeStepIndex}
            activeHighlights={highlights}
            formula={currentStep.formula_or_key_term}
          />
        );
    }
  };

  return (
    <Card className="flex flex-col gap-4 p-4 sm:p-6">
      {/* Header + Lesson Controls */}
      <div className="flex flex-wrap items-start justify-between gap-3 border-b border-white/10 pb-3.5">
        <div className="flex items-center gap-3">
          <LottieAccent active={isPlaying} />
          <div>
            <div className="flex flex-wrap items-center gap-2">
              <h2 className="text-lg font-bold text-white sm:text-xl">{plan.title}</h2>
              <Badge variant="indigo">
                Step {currentStep.step_number}/{plan.steps.length}
              </Badge>
            </div>
            <p className="text-xs font-medium text-[#C2C5DA]">{plan.subtitle}</p>
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-1.5">
          <Button variant="secondary" size="sm" onClick={onTogglePlay}>
            {isPlaying ? (
              <>
                <Pause className="h-3.5 w-3.5" aria-hidden="true" /> Pause
              </>
            ) : (
              <>
                <Play className="h-3.5 w-3.5" aria-hidden="true" /> Play
              </>
            )}
          </Button>
          <Button variant="outline" size="sm" onClick={onReplay}>
            <RotateCcw className="h-3.5 w-3.5" aria-hidden="true" /> Replay
          </Button>
          {onReplayStep ? (
            <Button variant="outline" size="sm" onClick={onReplayStep}>
              <Repeat1 className="h-3.5 w-3.5" aria-hidden="true" /> Replay step
            </Button>
          ) : null}
          {onNextStep && activeStepIndex < plan.steps.length - 1 ? (
            <Button variant="outline" size="sm" onClick={onNextStep}>
              <SkipForward className="h-3.5 w-3.5" aria-hidden="true" /> Next step
            </Button>
          ) : null}
          <Button
            variant={isSlow ? "accent" : "outline"}
            size="sm"
            onClick={onSlowDown}
          >
            <Gauge className="h-3.5 w-3.5" aria-hidden="true" />
            {isSlow ? "0.75x Slow" : "Slow down"}
          </Button>
          <Button variant="outline" size="sm" onClick={onExplainAgain}>
            <RefreshCw className="h-3.5 w-3.5" aria-hidden="true" /> Explain again
          </Button>

          <div className="inline-flex items-center gap-1 rounded-lg border border-white/15 bg-white/10 px-2">
            <Languages className="h-3.5 w-3.5 text-[#D8B4FE]" aria-hidden="true" />
            <label htmlFor="stage-lang-select" className="sr-only">
              Change language
            </label>
            <select
              id="stage-lang-select"
              value={language}
              onChange={(e) => onChangeLanguage(e.target.value as LanguageCode)}
              className="min-h-9 cursor-pointer bg-transparent text-xs font-semibold text-white focus:outline-none"
            >
              <option value="hinglish" className="bg-[#0E1430] text-white">Hinglish</option>
              <option value="hi" className="bg-[#0E1430] text-white">Hindi (हिन्दी)</option>
              <option value="en" className="bg-[#0E1430] text-white">English</option>
            </select>
          </div>
        </div>
      </div>

      {/* Main High-Contrast Visual Canvas */}
      <div
        data-testid="visual-stage-canvas"
        className="w-full rounded-2xl border border-white/20 bg-white p-3 text-[#15172B] sm:p-4"
      >
        {renderVisual()}
      </div>

      {/* Synchronized Narration Callout */}
      <div
        aria-live="polite"
        className="flex flex-col gap-1 rounded-xl border border-[#783CEB]/40 bg-[#783CEB]/15 px-4 py-3"
      >
        <span className="font-mono-label text-[10px] text-[#D8B4FE]">
          {currentStep.title}
        </span>
        <p className="text-sm font-medium text-white">{currentStep.display_text}</p>
      </div>

      {/* Interactive Timeline Scrubber */}
      <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-5">
        {plan.steps.map((step, idx) => {
          const active = idx === activeStepIndex;
          return (
            <button
              key={step.cue_id}
              type="button"
              onClick={() => onSelectStep(idx)}
              className={`min-h-11 cursor-pointer rounded-xl border p-2.5 text-left transition ${
                active
                  ? "border-[#783CEB] bg-gradient-to-r from-[#783CEB] to-[#2563EB] text-white shadow-md shadow-[#783CEB]/25"
                  : "border-white/10 bg-white/5 text-[#C2C5DA] hover:border-white/25 hover:text-white"
              }`}
            >
              <span className="font-mono-label block text-[9px] opacity-80">
                STEP 0{step.step_number}
              </span>
              <span className="font-display line-clamp-2 text-xs font-semibold">{step.title}</span>
            </button>
          );
        })}
      </div>
    </Card>
  );
}
