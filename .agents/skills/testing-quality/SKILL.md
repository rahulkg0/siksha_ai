---
name: testing-quality
description: >-
  Implements and runs automated quality verification for Shiksha AI using
  Pytest, Playwright, frontend unit/component tests, FastAPI API and WebSocket
  integration tests, Docker stack validation, and end-to-end user flows. Use
  when writing tests, setting up test harnesses, mocking AI/voice providers, or
  verifying releases.
---

# Testing & Quality — Shiksha AI

Quality assurance standards for Shiksha AI covering backend Pytest suites,
frontend tests, deterministic voice/LLM test doubles, Docker Compose smoke
checks, and Playwright end-to-end verification across mobile and desktop.

## Pre-Flight Inspection

Before writing or running tests:

1. Inspect existing test runners and configurations (`pyproject.toml`,
   `pytest.ini`, `package.json`, `playwright.config.*`, `docker-compose*.yml`).
2. Check whether test databases, Playwright browsers, or mock fixtures already
   exist before adding new dependencies.
3. Never hit live paid LLM, STT, or TTS APIs in routine CI/unit/integration
   tests—use deterministic fakes/fixtures.

## Implementation Standards

### Backend Testing (Pytest)
- Organize tests cleanly into `tests/unit/`, `tests/integration/`, and
  `tests/e2e/` with shared fixtures in `conftest.py`.
- Test against a real PostgreSQL test database (or isolated per-test
  transaction/schema rollback after running Alembic migrations) rather than
  substituting SQLite when testing Postgres-specific types or migrations.
- Cover critical Shiksha AI paths:
  - **REST APIs**: auth flows, role/ownership isolation (IDOR prevention),
    Pydantic validation errors, and error envelopes.
  - **WebSocket voice/tutoring**: handshake auth rejection, audio frame
    chunking, `barge_in` cancellation behavior, and `cue_id` emission order.
  - **AI teaching engine**: structured JSON output parsing, malformed LLM
    recovery, Class 6–8 NCERT scope, and adversarial child-safety / PII /
    prompt-injection inputs.
- Mock external STT/TTS/LLM gateways at the client adapter boundary with
  deterministic test doubles (including Hinglish and Hindi UTF-8 fixtures).

### Frontend & Component Testing
- Test React client components, hooks (VAD state machine, audio playback queue,
  cue-to-animation synchronization), and bilingual text rendering in isolation.
- Verify accessibility invariants: `aria-live` transcript updates, keyboard
  navigation, `>= 44px` interactive controls, and reduced-motion fallbacks.

### Playwright End-to-End Testing
- Test core user journeys across both **mobile viewport (`360x800`)** and
  **desktop (`1280x800`)**:
  1. Class/subject/chapter selection (e.g., Class 7 Science).
  2. Voice/text tutoring turn with mocked microphone/WebSocket audio stream,
     live bilingual transcript, and synchronized diagram cue transition.
  3. Student interruption (`barge-in`) halting playback and visual step cleanly.
  4. Formative quiz submission, misconception feedback, and persisted progress
     across page reload.
- Use resilient locators (`getByRole`, `getByLabel`, `getByText`)—avoid brittle
  CSS class or deep DOM selectors and arbitrary `waitForTimeout` sleeps.

### Docker & Stack Validation
- Validate Compose syntax (`docker compose config --quiet`), clean image builds,
  healthy service startup (`frontend`, `backend`, `postgres`), Alembic migration
  execution, `/health/ready` checks, and persistence across container restarts.
- Run Playwright E2E smoke tests against the containerized stack before release.

## Practical Workflow

1. **Map risk & test pyramid**: Identify unit, integration (DB + WebSocket),
   and E2E scope for the change.
2. **Build deterministic fixtures**: Provide fake STT/TTS/LLM adapters, fake
   audio streams in Playwright, and clean DB transaction/migration fixtures.
3. **Author targeted assertions**: Assert real behavior, HTTP/WS status codes,
   schema contracts, accessibility, and child-safety refusals.
4. **Execute & gate**: Run linter/typecheck, `pytest`, frontend tests,
   `playwright test`, and Docker smoke checks; report exact commands and results.

## Validation Checklist

- [ ] `pytest` unit and integration suites pass against migrated PostgreSQL test
      state with zero live third-party AI API calls.
- [ ] Child-safety guardrails, Hinglish/Hindi UTF-8 handling, and WebSocket
      `barge_in` cancellation are covered by automated tests.
- [ ] Frontend typecheck, build, and component tests pass cleanly.
- [ ] Playwright E2E tests pass on both mobile (`360x800`) and desktop
      viewports using role/label locators (no flaky fixed sleeps).
- [ ] Docker Compose build, health checks, and DB persistence checks succeed.
