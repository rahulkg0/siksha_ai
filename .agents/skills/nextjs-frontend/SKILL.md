---
name: nextjs-frontend
description: >-
  Builds and maintains the Shiksha AI web application using Next.js App Router,
  React, TypeScript, Tailwind CSS, shadcn/ui, and Framer Motion. Use when
  creating or modifying frontend pages, layouts, voice-first classroom UI,
  responsive views, client/server components, or optimizing web performance.
---

# Next.js Frontend — Shiksha AI

Engineering standards for the Shiksha AI student-facing web interface targeting
Indian students in Classes 6–8 across budget Android phones, tablets, and school
desktops on variable network connections.

## Pre-Flight Inspection

Before writing or modifying frontend code:

1. Inspect `package.json` and `tsconfig.json` (if present) to confirm the exact
   installed versions of `next`, `react`, `tailwindcss`, `framer-motion`, and
   `lucide-react`.
2. Check existing `components.json`, `tailwind.config.*`, or CSS `@theme`
   tokens before introducing new design primitives.
3. Coordinate with `ui-ux-pro-max` or `ui-styling` for design system tokens,
   and `educational-animation` / `voice-ai-engineering` for canvas and audio
   hooks.

## Implementation Standards

### Next.js App Router & TypeScript
- Default to **React Server Components (RSC)** for route shells, NCERT
  curriculum/chapter metadata, and initial session hydration.
- Add `'use client'` strictly at leaf boundaries that require browser APIs
  (`MediaRecorder`, `AudioContext`, WebSockets, Framer Motion gestures, or
  interactive quiz state).
- Enforce `strict: true` TypeScript; type all API/WebSocket payloads with shared
  discriminated unions (no `any` or unchecked type assertions).
- Use App Router route conventions: `loading.tsx` skeletons for slow 3G/4G
  networks, `error.tsx` boundaries with child-friendly retry prompts, and
  `not-found.tsx` for invalid chapter/topic routes.

### Tailwind CSS & shadcn/ui
- Build reusable primitives on `shadcn/ui` (Radix UI + Tailwind CSS) with
  `cn()` class merging and CVA variants.
- Keep touch targets at least `44x44px` (`min-h-11 min-w-11`) for primary
  voice-push/tap controls, subject cards, and quiz options.
- Design mobile-first (`360px` baseline common on entry-level Indian
  smartphones) and scale cleanly up to tablet split-view (`md:`/`lg:`) where
  the visual stage sits beside the live transcript/controls.
- Support bilingual Devanagari + Latin script rendering (`line-height` >= `1.5`
  for Hindi/Hinglish readability without glyph clipping).

### Framer Motion
- Wrap the app root (or lesson shell) in `<MotionConfig reducedMotion="user">`
  so OS reduced-motion preferences are honored automatically.
- Animate only GPU-composited properties (`transform`, `opacity`) for turn-taking
  indicators, transcript cards, and quiz feedback; avoid animating layout
  properties (`width`, `height`, `top`, `left`).
- Keep micro-interaction durations crisp (`150ms–250ms`) so voice state
  transitions (`listening` -> `thinking` -> `speaking`) feel immediate.

### Performance & Security
- Dynamically import (`next/dynamic` with `{ ssr: false }`) heavy client-only
  modules such as Three.js scenes, Lottie players, and audio worklets so the
  initial landing and lesson shell stay lightweight.
- Use `next/image` with explicit dimensions and `next/font` for fonts to keep
  CLS near zero.
- Never render raw LLM markdown/HTML via `dangerouslySetInnerHTML` without
  strict sanitization; never expose backend secrets or private keys in
  `NEXT_PUBLIC_*` variables.
- Store auth tokens in `HttpOnly` cookies rather than `localStorage` to protect
  student session credentials against XSS.

## Practical Workflow

1. **Discover context**: Read `package.json`, `app/` layout, and backend API
   contracts before scaffolding routes or components.
2. **Design the component boundary**: Separate server data fetching from client
   interactive islands (voice bar, visual canvas host, quiz card).
3. **Implement typed UI**: Build accessible `shadcn/ui` components with
   keyboard navigation (`Tab`, `Enter`, `Space`), ARIA live regions
   (`aria-live="polite"`) for AI captions/transcripts, and responsive breakpoints.
4. **Optimize bundle & states**: Lazy-load heavy visualizers, add loading/error/
   offline-recovery states, and verify TypeScript compilation and Next.js build.

## Validation Checklist

- [ ] `npm run typecheck` / `tsc --noEmit` passes with zero errors.
- [ ] `npm run build` succeeds without client-boundary or hydration warnings.
- [ ] Server vs. `'use client'` boundaries are minimal; Three.js/Lottie/audio
      modules are dynamically imported.
- [ ] Layout tested at `360px`, `768px`, and `1280px` with no horizontal
      overflow or clipped Hindi/English text.
- [ ] All interactive controls have visible focus rings, keyboard support, and
      `>= 44px` touch targets.
- [ ] `<MotionConfig reducedMotion="user">` is respected and no secrets exist in
      `NEXT_PUBLIC_*` env vars.
