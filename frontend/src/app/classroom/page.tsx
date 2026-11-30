"use client";

import React, { Suspense, useEffect, useRef } from "react";
import { useSearchParams } from "next/navigation";
import Link from "next/link";
import { motion } from "framer-motion";
import { BookOpenCheck, Sparkles } from "lucide-react";
import { useVoiceTutor } from "@/components/voice/useVoiceTutor";
import { VoiceController } from "@/components/voice/VoiceController";
import { VisualStage } from "@/components/animations/VisualStage";
import { TeacherDialoguePanel } from "@/components/classroom/TeacherDialoguePanel";
import { VideoExplainerPlayer } from "@/components/classroom/VideoExplainerPlayer";
import { Badge, Button, Card, Skeleton } from "@/components/ui/primitives";

function ClassroomContent() {
  const searchParams = useSearchParams();
  const initialQuery = searchParams.get("q");
  const autoLaunchedRef = useRef(false);

  const {
    student,
    voiceState,
    errorMessage,
    lesson,
    evaluation,
    activeStepIndex,
    isPlaying,
    liveTranscript,
    micLevel,
    speechRate,
    preferredLanguage,
    setSpeechRate,
    changeLessonLanguage,
    toggleSlowDown,
    submitQuestion,
    triggerFollowUp,
    submitStudentAnswer,
    startVoiceCapture,
    stopVoiceCapture,
    interrupt,
    togglePlayPause,
    replayLesson,
    replayCurrentStep,
    nextStep,
    selectStep,
  } = useVoiceTutor();

  useEffect(() => {
    if (initialQuery && student && !autoLaunchedRef.current) {
      autoLaunchedRef.current = true;
      submitQuestion(initialQuery);
    }
  }, [initialQuery, student, submitQuestion]);

  useEffect(() => {
    const onPrefsUpdated = (ev: Event) => {
      const detail = (ev as CustomEvent<{ preferred_language?: "en" | "hi" | "hinglish" }>).detail;
      if (detail?.preferred_language) {
        changeLessonLanguage(detail.preferred_language);
      }
    };
    window.addEventListener("shiksha:preferences-updated", onPrefsUpdated);
    return () => window.removeEventListener("shiksha:preferences-updated", onPrefsUpdated);
  }, [changeLessonLanguage]);

  const isGenerating = voiceState === "processing" || voiceState === "generating";

  return (
    <motion.div
      initial={{ opacity: 0, y: 6 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.2 }}
      className="flex flex-col gap-5"
    >
      {/* Classroom Header */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-white">AI Dynamic Visual Classroom</h1>
          <p className="text-xs font-medium text-[#C2C5DA] sm:text-sm">
            {student
              ? `${student.display_name} • Class ${student.class_level} • Voice-first dynamic teaching engine`
              : "Connecting to your Shiksha AI teacher..."}
          </p>
        </div>

        {lesson ? (
          <Link
            href={`/quiz?topic=${encodeURIComponent(lesson.topic_slug)}&subject=${encodeURIComponent(lesson.subject)}`}
          >
            <Button variant="secondary" size="sm">
              <BookOpenCheck className="h-4 w-4" aria-hidden="true" />
              Practise {lesson.topic_title.split(":")[0]} Quiz
            </Button>
          </Link>
        ) : null}
      </div>

      {/* Main Studio Area */}
      {isGenerating && !lesson ? (
        <div className="grid gap-5 lg:grid-cols-12">
          <Card className="flex flex-col gap-4 lg:col-span-8">
            <Skeleton className="h-8 w-64" />
            <Skeleton className="h-80 w-full rounded-2xl" />
            <div className="grid grid-cols-5 gap-2">
              {[0, 1, 2, 3, 4].map((i) => (
                <Skeleton key={i} className="h-14" />
              ))}
            </div>
          </Card>
          <Card className="flex flex-col gap-3 lg:col-span-4">
            <Skeleton className="h-6 w-40" />
            <Skeleton className="h-24 w-full" />
            <Skeleton className="h-32 w-full" />
          </Card>
        </div>
      ) : lesson ? (
        <div className="grid items-start gap-5 lg:grid-cols-12">
          <div className="flex flex-col gap-4 lg:col-span-8">
            <VideoExplainerPlayer
              lesson={lesson}
              classLevel={(student?.class_level as 6 | 7 | 8) || 7}
              autoGenerate
            />
            <VisualStage
              plan={lesson.visual_plan}
              activeStepIndex={activeStepIndex}
              isPlaying={isPlaying}
              speechRate={speechRate}
              language={lesson.detected_language}
              onSelectStep={selectStep}
              onTogglePlay={togglePlayPause}
              onReplay={replayLesson}
              onReplayStep={replayCurrentStep}
              onNextStep={nextStep}
              onSlowDown={toggleSlowDown}
              onExplainAgain={() => triggerFollowUp("step_by_step")}
              onChangeLanguage={changeLessonLanguage}
            />
          </div>
          <div className="lg:col-span-4">
            <TeacherDialoguePanel
              lesson={lesson}
              evaluation={evaluation}
              isBusy={isGenerating}
              isSpeaking={voiceState === "speaking" || voiceState === "playing"}
              onFollowUp={triggerFollowUp}
              onSubmitAnswer={submitStudentAnswer}
              onSpeakAnswer={(fillAnswer) => startVoiceCapture(fillAnswer)}
            />
          </div>
        </div>
      ) : (
        <Card className="flex flex-col items-center gap-4 bg-white/5 py-14 text-center">
          <span className="flex h-14 w-14 items-center justify-center rounded-2xl bg-gradient-to-br from-[#783CEB] to-[#2563EB] text-white shadow-lg shadow-[#783CEB]/30">
            <Sparkles className="h-7 w-7" aria-hidden="true" />
          </span>
          <div className="max-w-lg">
            <h2 className="text-xl font-bold text-white">
              Ask Any Educational Question Below
            </h2>
            <p className="mt-1.5 text-sm text-[#C2C5DA]">
              Speak or type any question across Biology, Physics, Chemistry, Mathematics, Geography,
              History, or English—Shiksha AI plans a live visual demonstration and narrates naturally.
            </p>
          </div>
          <div className="flex flex-wrap justify-center gap-2">
            <Badge variant="indigo">2D & 3D Simulations</Badge>
            <Badge variant="orange">Step-by-Step Math & Graphs</Badge>
            <Badge variant="green">Hindi • English • Hinglish</Badge>
          </div>
        </Card>
      )}

      {/* Docked Voice & Text Bar cleanly positioned below the stage without overlapping buttons */}
      <div className="pt-1">
        <VoiceController
          voiceState={voiceState}
          errorMessage={errorMessage}
          liveTranscript={liveTranscript}
          micLevel={micLevel}
          preferredLanguage={preferredLanguage}
          speechRate={speechRate}
          hasLesson={Boolean(lesson)}
          onLanguageChange={changeLessonLanguage}
          onRateChange={setSpeechRate}
          onAskText={(q) => submitQuestion(q)}
          onStartListening={() => startVoiceCapture((text) => submitQuestion(text))}
          onStopListening={stopVoiceCapture}
          onInterrupt={interrupt}
          onReplay={replayLesson}
        />
      </div>
    </motion.div>
  );
}

export default function ClassroomPage() {
  return (
    <Suspense
      fallback={
        <Card className="flex flex-col gap-4">
          <Skeleton className="h-8 w-56" />
          <Skeleton className="h-80 w-full" />
        </Card>
      }
    >
      <ClassroomContent />
    </Suspense>
  );
}
