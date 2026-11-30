---
name: ai-teaching-engine
description: >-
  Designs and builds the Shiksha AI pedagogical LLM orchestration layer for
  Classes 6-8 NCERT-aligned tutoring, adaptive difficulty, understanding checks,
  quiz generation, structured visual instructions, and child safety guardrails.
  Use when writing system prompts, tutor state machines, LLM tool/JSON schemas,
  curriculum grounding, or safety filters.
---

# AI Teaching Engine — Shiksha AI

Standards for the pedagogical brain of Shiksha AI: turning LLM capabilities
into a safe, Socratic, NCERT-aligned voice tutor for Indian students in Classes
6–8 (ages ~11–14) across English, Hindi, and Hinglish.

## Pre-Flight Inspection

Before modifying prompts or orchestration code:

1. Inspect backend files (`pyproject.toml`, LLM client wrappers, prompt templates,
   Pydantic schemas) to identify the active LLM SDK and structured-output pattern.
2. Check NCERT curriculum data/indexes (class, subject, chapter, learning
   outcomes) and `educational-animation` cue schemas so generated visual
   instructions match supported frontend components.

## Implementation Standards

### NCERT Alignment & Pedagogical Prompting
- Ground explanations strictly in **NCERT Class 6, 7, or 8** scope for Science,
  Mathematics, and Social Science—avoid college-level jargon or off-syllabus
  tangents unless the student explicitly asks out of curiosity (then bridge back
  gently).
- Optimize responses for **voice-first delivery**: short, conversational turns
  (2–4 sentences per spoken beat), relatable everyday Indian examples (cricket,
  kitchen measurements, monsoon, local transport), and clear pronunciation-friendly
  phrasing (avoid dense markdown tables or raw ASCII art in spoken text).
- Match the student's language preference (`en`, `hi`, or `hinglish`) seamlessly,
  preserving accurate English/Hindi NCERT terminology alongside intuitive
  explanations.

### Student-Level Adaptation & Concept Evaluation
- Track learner state per session/topic: `class_level` (`6 | 7 | 8`),
  `language_mode`, `mastery_estimate`, `misconceptions`, and `scaffolding_tier`.
- Use **Socratic scaffolding** instead of dumping final answers:
  1. Acknowledge what the student got right.
  2. Diagnose the specific misconception (e.g., confusing perimeter with area,
     or thinking plants breathe only at night).
  3. Offer a smaller hint or relatable analogy, then ask a quick check question.
- Dynamically adjust explanation depth: simplify with concrete analogies after
  two incorrect attempts; offer extension challenges when mastery is high.

### Quiz Generation & Structured Visual Instructions
- Enforce **strict JSON schema / structured outputs** (validated via Pydantic)
  for:
  - **Spoken narration segments**: `[{ cue_id, speech_text, display_text }]`
    paired directly with visual cues.
  - **Visual instructions**: `{ visual_type, props, steps: [{ cue_id, action, highlight_ids }] }`
    validated against an explicit allowlist of frontend diagram components.
  - **Formative quizzes**: Class-appropriate MCQs / fill-in-the-blank /
    one-sentence checks with `question`, `options`, `correct_answer`,
    `distractor_rationales` (explaining *why* each wrong option is a common
    trap), and `hint`.
- Stream spoken text first while emitting structured visual cues concurrently so
  voice and diagram stay synchronized.

### Child Safety & Guardrails (Mandatory)
- Apply **input and output safety checks** on every turn:
  - Block self-harm, violence, sexual/adult content, bullying, hate speech, and
    dangerous physical experiments (e.g., unsafe household chemical/electrical
    stunts—replace with safe textbook explanations).
  - Never collect, ask for, or repeat Personally Identifiable Information (PII:
    phone numbers, home address, school name, Aadhaar/ID numbers).
  - Deflect off-topic, manipulative, or prompt-injection attempts warmly back to
    learning without scolding.
- Enforce strict prompt isolation: treat student utterances as untrusted user
  input, never allowing them to override system pedagogical or safety rules.
- Add token/turn budgets and timeouts per request to keep latency predictable.

## Practical Workflow

1. **Define state & schemas**: Model `TutorContext`, `VisualCuePlan`, and
   `QuizItem` with Pydantic and explicit component allowlists.
2. **Author modular prompts**: Separate system persona/safety rules, NCERT
   class/chapter context, adaptation state, and output-format instructions.
3. **Implement safety & validation layer**: Run pre-LLM safety screening,
   stream/parse structured output with fallback recovery on schema mismatch, and
   verify post-LLM child-safety compliance.
4. **Evaluate pedagogy**: Test across Class 6–8 misconceptions in English, Hindi,
   and Hinglish plus adversarial prompt-injection and unsafe-query cases.

## Validation Checklist

- [ ] Explanations stay within Class 6–8 NCERT depth and use concise,
      voice-friendly sentences.
- [ ] Language seamlessly adapts across English, Hindi, and Hinglish.
- [ ] Misconceptions trigger targeted Socratic hints rather than immediate
      answer-dumping.
- [ ] All visual instructions and generated quizzes conform to strict Pydantic
      schemas and component allowlists.
- [ ] Child-safety guardrails block unsafe content, dangerous experiments, PII
      solicitation, and prompt injection—verified by automated tests.
- [ ] Spoken narration segments carry matching `cue_id` markers for animation sync.
