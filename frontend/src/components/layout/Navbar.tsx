"use client";

import React, { useEffect, useRef, useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { AnimatePresence, motion } from "framer-motion";
import {
  BarChart3,
  BookOpenCheck,
  Check,
  Compass,
  Home,
  Menu,
  User,
  X,
} from "lucide-react";
import { ensureDemoSession, fetchHealthStatus, updateOnboarding } from "@/lib/api";
import type { HealthStatusResponse, LanguageCode, StudentProfile } from "@/lib/types";
import { cn } from "@/lib/utils";

const NAV_ITEMS = [
  { href: "/", label: "Home", icon: Home },
  { href: "/#topics", label: "Explore Lessons", icon: Compass },
  { href: "/quiz", label: "Practice", icon: BookOpenCheck },
  { href: "/dashboard", label: "Progress", icon: BarChart3 },
];

const ALL_SUBJECTS = ["Science", "Mathematics", "Social Science", "English"];

export function Navbar() {
  const pathname = usePathname();
  const [mobileOpen, setMobileOpen] = useState(false);
  const [profileOpen, setProfileOpen] = useState(false);
  const [student, setStudent] = useState<StudentProfile | null>(null);
  const [healthStatus, setHealthStatus] = useState<HealthStatusResponse | null>(null);
  const [classLevel, setClassLevel] = useState<6 | 7 | 8>(7);
  const [language, setLanguage] = useState<LanguageCode>("hinglish");
  const [subjects, setSubjects] = useState<string[]>(ALL_SUBJECTS);
  const [saving, setSaving] = useState(false);
  const [savedNotice, setSavedNotice] = useState(false);
  const popoverRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    ensureDemoSession()
      .then((profile) => {
        setStudent(profile);
        setClassLevel((profile.class_level as 6 | 7 | 8) || 7);
        setLanguage(profile.preferred_language);
        if (profile.subjects.length > 0) setSubjects(profile.subjects);
      })
      .catch(() => {});
    fetchHealthStatus()
      .then((status) => setHealthStatus(status))
      .catch(() => {});
  }, [pathname]);

  useEffect(() => {
    setMobileOpen(false);
    setProfileOpen(false);
  }, [pathname]);

  useEffect(() => {
    const handleOutside = (e: MouseEvent) => {
      if (popoverRef.current && !popoverRef.current.contains(e.target as Node)) {
        setProfileOpen(false);
      }
    };
    if (profileOpen) {
      document.addEventListener("mousedown", handleOutside);
    }
    return () => document.removeEventListener("mousedown", handleOutside);
  }, [profileOpen]);

  const toggleSubject = (sub: string) => {
    setSubjects((prev) => {
      if (prev.includes(sub)) {
        return prev.length > 1 ? prev.filter((s) => s !== sub) : prev;
      }
      return [...prev, sub];
    });
  };

  const handleSavePreferences = async () => {
    setSaving(true);
    setSavedNotice(false);
    try {
      const updated = await updateOnboarding({
        class_level: classLevel,
        preferred_language: language,
        subjects,
      });
      setStudent(updated);
      setSavedNotice(true);
      window.setTimeout(() => setSavedNotice(false), 1800);
      window.dispatchEvent(new CustomEvent("shiksha:preferences-updated", { detail: updated }));
    } catch {
      // ignore transient error
    } finally {
      setSaving(false);
    }
  };

  return (
    <header className="sticky top-0 z-40 border-b border-white/10 bg-[#080B1A]/75 backdrop-blur-xl">
      <div className="mx-auto flex h-14 max-w-6xl items-center justify-between gap-4 px-4 sm:px-6 lg:px-8">
        {/* Left: Shiksha AI Logo & Name */}
        <Link
          href="/"
          className="flex items-center gap-2.5 rounded-lg py-1 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#783CEB]"
        >
          <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-gradient-to-br from-[#783CEB] to-[#2563EB] text-white shadow-[0_0_18px_rgba(120,60,235,0.45)]">
            <svg
              viewBox="0 0 24 24"
              className="h-4 w-4"
              fill="none"
              stroke="currentColor"
              strokeWidth="2.2"
              strokeLinecap="round"
              strokeLinejoin="round"
              aria-hidden="true"
            >
              <path d="M12 3L2 8l10 5 10-5-10-5z" />
              <path d="M6 10.5V16c0 1.7 2.7 3 6 3s6-1.3 6-3v-5.5" />
            </svg>
          </span>
          <span className="font-display whitespace-nowrap text-base font-bold tracking-tight text-white">
            Shiksha AI
          </span>
          {healthStatus?.demo_mode ? (
            <span
              data-testid="demo-mode-badge"
              title="Zero-API-key Demo Mode: Built-in NCERT/STEM visual engine + Browser SpeechSynthesis"
              className="hidden rounded-full border border-amber-400/40 bg-amber-500/15 px-2 py-0.5 text-[10px] font-bold tracking-wide text-amber-200 sm:inline-flex"
            >
              DEMO MODE
            </span>
          ) : null}
        </Link>

        {/* Right: Minimal Navigation & Student Profile */}
        <div className="flex items-center gap-1 lg:gap-2">
          <nav aria-label="Primary navigation" className="hidden items-center gap-0.5 md:flex lg:gap-1">
            {NAV_ITEMS.map(({ href, label, icon: Icon }) => {
              const active = href === "/" ? pathname === "/" : pathname === href;
              return (
                <Link
                  key={href}
                  href={href}
                  className={cn(
                    "font-display inline-flex min-h-9 items-center gap-1.5 whitespace-nowrap rounded-lg px-2.5 py-1.5 text-[13px] font-semibold transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#783CEB] lg:px-3 lg:text-sm",
                    active
                      ? "bg-white/10 text-white"
                      : "text-[#C2C5DA] hover:bg-white/5 hover:text-white"
                  )}
                >
                  <Icon className="h-3.5 w-3.5 shrink-0" aria-hidden="true" />
                  <span>{label}</span>
                </Link>
              );
            })}
          </nav>

          {/* Compact Student Profile Control */}
          <div className="relative" ref={popoverRef}>
            <button
              type="button"
              aria-label="Student Profile"
              aria-expanded={profileOpen}
              onClick={() => setProfileOpen((o) => !o)}
              className="inline-flex min-h-9 cursor-pointer items-center gap-2 whitespace-nowrap rounded-lg border border-white/15 bg-white/5 py-1 pl-1.5 pr-3 text-xs text-white transition hover:border-white/30 hover:bg-white/10"
            >
              <span className="flex h-6 w-6 items-center justify-center rounded-md bg-gradient-to-br from-[#783CEB] to-[#D946A8] text-white">
                <User className="h-3.5 w-3.5" aria-hidden="true" />
              </span>
              <span className="font-mono-label hidden text-[10px] sm:inline">
                {student ? `C${student.class_level} · ${student.preferred_language === "hi" ? "HI" : student.preferred_language === "hinglish" ? "HINGLISH" : "EN"}` : "PROFILE"}
              </span>
              <span className="font-mono-label text-[10px] sm:hidden">PROFILE</span>
            </button>

            <AnimatePresence>
              {profileOpen ? (
                <motion.div
                  initial={{ opacity: 0, y: 6, scale: 0.98 }}
                  animate={{ opacity: 1, y: 0, scale: 1 }}
                  exit={{ opacity: 0, y: 6, scale: 0.98 }}
                  transition={{ duration: 0.15 }}
                  className="absolute right-0 mt-2 w-72 rounded-xl border border-white/15 bg-[#0E1430]/95 p-4 shadow-2xl backdrop-blur-xl"
                >
                  <div className="mb-3 flex items-center justify-between">
                    <p className="font-mono-label text-[10px] text-[#C2C5DA]">
                      Student Preferences
                    </p>
                    {student ? (
                      <span className="text-xs font-semibold text-white">
                        {student.display_name.split(" ")[0]}
                      </span>
                    ) : null}
                  </div>

                  {/* Class 6, 7, 8 */}
                  <div className="mb-3">
                    <span className="mb-1.5 block text-xs font-semibold text-[#C2C5DA]">
                      Class
                    </span>
                    <div className="grid grid-cols-3 gap-1.5">
                      {([6, 7, 8] as const).map((cls) => (
                        <button
                          key={cls}
                          type="button"
                          onClick={() => setClassLevel(cls)}
                          className={`min-h-8 cursor-pointer rounded-lg border text-xs font-semibold transition ${
                            classLevel === cls
                              ? "border-[#783CEB] bg-[#783CEB]/25 text-white"
                              : "border-white/10 bg-white/5 text-[#C2C5DA] hover:text-white"
                          }`}
                        >
                          Class {cls}
                        </button>
                      ))}
                    </div>
                  </div>

                  {/* Language */}
                  <div className="mb-3">
                    <span className="mb-1.5 block text-xs font-semibold text-[#C2C5DA]">
                      Language
                    </span>
                    <div className="grid grid-cols-3 gap-1.5">
                      {(
                        [
                          { id: "hinglish", label: "Hinglish" },
                          { id: "hi", label: "Hindi" },
                          { id: "en", label: "English" },
                        ] as const
                      ).map((item) => (
                        <button
                          key={item.id}
                          type="button"
                          onClick={() => setLanguage(item.id)}
                          className={`min-h-8 cursor-pointer rounded-lg border text-xs font-semibold transition ${
                            language === item.id
                              ? "border-[#D946A8] bg-[#D946A8]/25 text-white"
                              : "border-white/10 bg-white/5 text-[#C2C5DA] hover:text-white"
                          }`}
                        >
                          {item.label}
                        </button>
                      ))}
                    </div>
                  </div>

                  {/* Subjects */}
                  <div className="mb-4">
                    <span className="mb-1.5 block text-xs font-semibold text-[#C2C5DA]">
                      Preferred Subjects
                    </span>
                    <div className="grid grid-cols-2 gap-1.5">
                      {ALL_SUBJECTS.map((sub) => {
                        const selected = subjects.includes(sub);
                        return (
                          <button
                            key={sub}
                            type="button"
                            onClick={() => toggleSubject(sub)}
                            className={`flex min-h-8 cursor-pointer items-center justify-between rounded-lg border px-2.5 text-xs font-medium transition ${
                              selected
                                ? "border-[#2563EB]/60 bg-[#2563EB]/25 text-white"
                                : "border-white/10 bg-white/5 text-[#C2C5DA]"
                            }`}
                          >
                            <span>{sub === "Mathematics" ? "Math" : sub === "Social Science" ? "Social" : sub}</span>
                            {selected ? <Check className="h-3 w-3" /> : null}
                          </button>
                        );
                      })}
                    </div>
                  </div>

                  <button
                    type="button"
                    disabled={saving}
                    onClick={handleSavePreferences}
                    className="flex min-h-9 w-full cursor-pointer items-center justify-center gap-1.5 rounded-lg bg-gradient-to-r from-[#783CEB] to-[#2563EB] px-3 text-xs font-semibold text-white transition hover:brightness-110 disabled:opacity-50"
                  >
                    {savedNotice ? (
                      <>
                        <Check className="h-3.5 w-3.5" /> Saved
                      </>
                    ) : saving ? (
                      "Saving..."
                    ) : (
                      "Save Preferences"
                    )}
                  </button>
                </motion.div>
              ) : null}
            </AnimatePresence>
          </div>

          <button
            type="button"
            aria-label={mobileOpen ? "Close menu" : "Open menu"}
            aria-expanded={mobileOpen}
            onClick={() => setMobileOpen((o) => !o)}
            className="inline-flex h-9 w-9 cursor-pointer items-center justify-center rounded-lg border border-white/15 bg-white/5 text-white hover:bg-white/10 md:hidden"
          >
            {mobileOpen ? <X className="h-4 w-4" /> : <Menu className="h-4 w-4" />}
          </button>
        </div>
      </div>

      {/* Mobile Drawer */}
      <AnimatePresence>
        {mobileOpen ? (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: "auto" }}
            exit={{ opacity: 0, height: 0 }}
            transition={{ duration: 0.16 }}
            className="overflow-hidden border-t border-white/10 bg-[#080B1A]/95 backdrop-blur-xl md:hidden"
          >
            <nav aria-label="Mobile navigation" className="flex flex-col gap-1 px-4 py-2.5">
              {NAV_ITEMS.map(({ href, label, icon: Icon }) => {
                const active = href === "/" ? pathname === "/" : pathname === href;
                return (
                  <Link
                    key={href}
                    href={href}
                    className={cn(
                      "font-display flex min-h-10 items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium",
                      active
                        ? "bg-white/10 font-semibold text-white"
                        : "text-[#C2C5DA] hover:bg-white/5 hover:text-white"
                    )}
                  >
                    <Icon className="h-4 w-4" aria-hidden="true" />
                    <span>{label}</span>
                  </Link>
                );
              })}
            </nav>
          </motion.div>
        ) : null}
      </AnimatePresence>
    </header>
  );
}
