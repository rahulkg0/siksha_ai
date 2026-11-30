---
name: educational-animation
description: >-
  Designs and builds interactive educational visuals for Shiksha AI using SVG
  animations, Lottie, and Three.js synchronized with AI voice narration. Use
  when creating animated NCERT science processes, Class 6-8 mathematical
  visualizations, interactive diagrams, reusable lesson visual components, or
  narration-to-timeline cue synchronization.
---

# Educational Animation — Shiksha AI

Standards for building clear, accurate, narration-synchronized visual
explanations for Class 6–8 Science and Mathematics (e.g., photosynthesis,
human digestive system, electric circuits, fractions, geometry, algebraic
balances) that run smoothly on low-to-mid-tier devices.

## Pre-Flight Inspection

Before creating visual components:

1. Inspect `package.json` to verify installed animation libraries (`framer-motion`,
   `lottie-react` or `lottie-web`, `three`, `@react-three/fiber`, `@react-three/drei`).
2. Inspect the structured visual instruction schema produced by the
   `ai-teaching-engine` so component props and cue IDs match backend payloads.
3. Check `voice-ai-engineering` playback timing events (`word`/`cue`/audio clock)
   before wiring synchronization hooks.

## Implementation Standards

### Choosing the Right Rendering Medium
- **Inline Animated SVG**: Default choice for Class 6–8 diagrams (ray optics,
  circuits, cell organelles, number lines, geometric constructions, fraction
  bars). Crisp at any DPI, tiny payload, full DOM accessibility, and effortless
  step highlighting via CSS/Framer Motion.
- **Lottie (JSON)**: Use for pre-authored character reactions, celebratory quiz
  feedback, or continuous illustrative loops (e.g., water cycle clouds) where
  vector illustration fidelity matters. Keep asset JSON files small (`< 100 KB`).
- **Three.js / WebGL**: Reserve for genuinely 3D concepts (solar system orbits,
  molecular geometry, 3D solids/nets, Earth's rotation/seasons). Load via
  `next/dynamic(..., { ssr: false })` with a static SVG/image fallback when
  WebGL context creation fails or hardware is constrained.

### Narration-Animation Synchronization
- Drive visual transitions from an **audio-clock cue timeline** (cue markers or
  timestamps emitted with TTS chunks), never brittle fixed `setTimeout` chains.
- Support deterministic state transitions: `play`, `pause`, `seekToStep(stepId)`,
  `replayStep()`, and immediate reset/halt on student voice barge-in
  (interruption).
- Highlight the currently narrated element (stroke pulse, label badge, gentle
  camera focus) while dimming inactive parts to reduce cognitive load for
  11–14 year old learners.

### Reusable Educational Primitives
- Parameterize diagrams with clean typed props (e.g., `numerator`/`denominator`,
  `angleDegrees`, `circuitClosed`, `activeCueId`, `language: 'en' | 'hi' | 'hinglish'`).
- Keep labels short, bilingual-ready, and positioned without overlapping
  diagram geometry; use `<title>`/`<desc>` and `aria-label` on SVG elements.
- Provide interactive manipulation controls (sliders, draggable points, toggle
  switches) that immediately update mathematical invariants (e.g., triangle
  angle sum `= 180 deg`).

### Performance & Resource Hygiene
- Dispose all Three.js geometries, materials, textures, and `requestAnimationFrame`
  loops on component unmount to prevent WebGL memory leaks across lessons.
- Cap Three.js pixel ratio (`Math.min(window.devicePixelRatio, 2)`) and pause
  render loops when the tab is hidden (`visibilitychange`) or lesson is paused.
- Validate/sanitize any AI-generated visual instruction JSON against a strict
  whitelist of component types and safe numeric bounds before rendering.

## Practical Workflow

1. **Map pedagogy to cues**: Break the NCERT concept into 3–6 discrete visual
   steps aligned with narration cue IDs (`step-1`, `step-2`, ...).
2. **Select medium**: Pick SVG for 2D/labeled processes, Lottie for character/loop
   accents, or Three.js (with fallback) for spatial 3D concepts.
3. **Build reusable component**: Expose `activeCueId`, `playbackState`,
   `onInteract`, and localized label props; validate AI cue schemas strictly.
4. **Synchronize & test**: Bind to the TTS audio clock/cue events and verify
   pause, replay, and voice interruption cleanly stop or rewind animations.

## Validation Checklist

- [ ] Visual concept is scientifically/mathematically accurate for Classes 6–8.
- [ ] Animation transitions are driven by narration cue IDs/timestamps rather
      than hardcoded `setTimeout` delays.
- [ ] Voice interruption (`barge-in`) and pause immediately pause/sync visuals.
- [ ] Three.js scenes dynamically load client-side, cap DPR `<= 2`, dispose GPU
      resources on unmount, and degrade gracefully if WebGL is unavailable.
- [ ] Reduced-motion preferences replace continuous motion with clear static
      step-by-step highlights.
- [ ] AI-generated visual instruction payloads are schema-validated before
      rendering.
