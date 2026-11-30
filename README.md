# Shiksha AI

**Learn by Speaking. Understand by Watching.**

Shiksha AI is a multilingual, voice-first AI learning platform built for Indian students in **Classes 6–8** across **Science, Mathematics, Social Science, and English**.

### Problem & Solution

- **Problem:** Millions of Indian school students in Classes 6–8 struggle with text-heavy, English-only learning apps and passive memorization, especially when comfortable thinking in Hindi or Hinglish.
- **Solution:** Students ask questions by speaking (or typing) in **Hindi, English, or Hinglish**, watch synchronized step-by-step interactive SVG/D3/Three.js visual explanations narrated aloud, answer conversational check-understanding questions, practise NCERT-aligned quizzes, and track mastery in a persistent dashboard.

---

## Features

- **AI Animated Teaching Engine**: Matches student questions to NCERT Class 6–8 concepts, generates structured explanations, selects whitelisted interactive visual components (animated SVG diagrams, Lottie pulse cues, and dynamic Three.js 3D models), and synchronizes each visual highlight step with AI voice narration.
- **Multilingual Voice AI System**: Microphone capture with echo cancellation, noise suppression, silence detection, live audio level meter, Hindi (`hi-IN`), Indian English (`en-IN`), and Hinglish auto-detection, speech synthesis playback controls (speed, pause/play, replay), instant voice interruption (`barge-in`), and text input fallback.
- **Interactive AI Teacher**: Follows every explanation with a concept-check question, evaluates spoken or typed student answers for missing concepts and misconceptions, and provides one-click adaptation modes:
  - *Explain in simple words*
  - *Explain in Hindi*
  - *Give an example*
  - *Show another animation*
  - *Explain step by step*
- **Student Dashboard & NCERT Quizzes**: Onboarding (class 6/7/8, preferred language, subjects), interactive quizzes with hints and explanations, recent lessons, quiz score history, strong vs. weak topics, and recommended next lessons persisted in PostgreSQL.
- **Multi-Provider AI with Graceful Fallback**: Uses Google Gemini or OpenAI (Chat + Whisper STT + TTS) when credentials are configured, and seamlessly falls back to a built-in NCERT Class 6–8 structured curriculum engine and browser Web Speech APIs when running offline or without API keys.
- **Child Safety & Security**: Input/output safety filtering, prompt-injection defense, automatic PII scrubbing (phone numbers, emails, 12-digit IDs), PBKDF2 password hashing, `HttpOnly` JWT session cookies, rate limiting, and zero raw audio disk storage.

---

## Architecture

```text
+-------------------------------------------------------------------+
|                     Next.js 15 App Router (UI)                    |
|  Home/Onboarding | AI Classroom | Practice Quiz | Progress Dash   |
|  VoiceController (Web Speech + AudioContext + Barge-In)           |
|  VisualStage (SVG Diagrams + Lottie + Three.js 3D Solar System)   |
+------------------------------+------------------------------------+
                               | REST + WebSocket (/api/v1/ws/tutor)
                               v
+-------------------------------------------------------------------+
|                     FastAPI Backend (Python)                      |
|  Auth | Language Detection | Child Safety | Visual & Animation    |
|  AI Teaching (Gemini/OpenAI + NCERT Fallback) | Evaluation | Quiz |
|  Speech (Whisper/Gemini STT + OpenAI TTS / Browser Cues) | History|
+------------------------------+------------------------------------+
                               | SQLAlchemy 2 Async + Alembic
                               v
+-------------------------------------------------------------------+
|                   PostgreSQL 16 (Persistent Volume)               |
|  students | learning_sessions | lesson_messages | quiz_attempts   |
|  topic_progress                                                   |
+-------------------------------------------------------------------+
```

> **Visual Safety Principle:** AI responses never generate or execute arbitrary code. The teaching engine emits structured JSON cue plans mapped strictly to predefined, schema-validated frontend components (`photosynthesis`, `fraction_visualizer`, `water_cycle`, `electric_circuit`, `grammar_sentence`, `solar_system_3d`).

---

## Technology Stack

- **Frontend**: Next.js 15 (App Router, `standalone` output), React 19, TypeScript, Tailwind CSS v4, Framer Motion, Three.js, `lottie-web`, Lucide icons
- **Backend**: Python 3.9+/3.11, FastAPI, Pydantic v2, SQLAlchemy 2 (async), Alembic, `asyncpg`, `httpx`, PyJWT
- **Database**: PostgreSQL 16 (with SQLite `aiosqlite` support for isolated unit/integration tests)
- **DevOps & Testing**: Multi-stage Dockerfiles, Docker Compose, Pytest, `pytest-asyncio`, Playwright

---

## Project Structure

```text
Siksha_ai/
├── backend/
│   ├── alembic/                    # Alembic migrations (0001_initial_schema.py)
│   ├── app/
│   │   ├── api/                    # REST routers & WebSocket /api/v1/ws/tutor
│   │   ├── core/                   # Config, JSON logging, security, exceptions
│   │   ├── curriculum/             # NCERT Class 6-8 structured knowledge base
│   │   ├── db/                     # SQLAlchemy models & async session
│   │   ├── schemas/                # Pydantic v2 request/response DTOs
│   │   └── services/               # 10 modular domain services
│   ├── tests/                      # Pytest unit, API integration & WS tests
│   ├── Dockerfile
│   └── pyproject.toml
├── frontend/
│   ├── src/
│   │   ├── app/                    # /, /classroom, /quiz, /dashboard
│   │   ├── components/
│   │   │   ├── animations/         # Photosynthesis, Fractions, WaterCycle, Circuit, Grammar, SolarSystem3D
│   │   │   ├── classroom/          # TeacherDialoguePanel & understanding check
│   │   │   ├── layout/             # Navbar
│   │   │   ├── ui/                 # Accessible UI primitives
│   │   │   └── voice/              # useVoiceTutor hook & VoiceController
│   │   └── lib/                    # API client & TypeScript types
│   ├── tests/e2e/                  # Playwright E2E specs (desktop & mobile)
│   ├── Dockerfile
│   └── package.json
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## Prerequisites

- **For Docker deployment (recommended)**:
  - Docker Engine & Docker Compose v2 (`docker compose`)
- **For local development**:
  - Python 3.9+ (3.11 recommended) and `pip`
  - Node.js 20+ (Node 22 LTS recommended) and `npm`
  - PostgreSQL 16 (or SQLite for quick local/test runs)
  - FFmpeg & FFprobe (optional, only required for local HyperFrames MP4 rendering)

---

## One-Command Docker Startup (No `.env` or API Keys Required)

```bash
git clone https://github.com/rahulkg0/siksha_ai.git
cd siksha_ai
docker compose up --build
```

Open **`http://localhost:3000`** in your browser.

This starts:
- `postgres` on an internal-only Docker network (`shiksha_internal`) with persistent volume `pgdata`
- `backend` on `http://localhost:8000` (automatically runs `alembic upgrade head` before starting Uvicorn)
- `frontend` on `http://localhost:3000` (browser calls `NEXT_PUBLIC_API_URL=http://localhost:8000`; SSR uses `INTERNAL_API_URL=http://backend:8000`)

Verify backend readiness:

```bash
curl http://localhost:8000/health/ready
```

Stop containers (preserving database data):

```bash
docker compose down
```

---

## Demo Mode (Zero-Config Startup)

Shiksha AI starts and runs out-of-the-box **without a `.env` file or any external API keys**:
- **Homepage & Demo Student Login**: `POST /api/v1/auth/demo` signs in as demo student *Aarav Sharma (Class 7)*.
- **Curriculum & Dynamic STEM Engine**: Built-in NCERT Class 6–8 knowledge base + SymPy math solver + D3/SVG/Three.js visual plans work offline.
- **Interactive Classroom & Follow-ups**: Text questions, follow-up adaptations (*Simple words*, *Hindi*, *Example*, *Step-by-step*), and student answer evaluation work without external LLMs.
- **Voice & Visuals**: Falls back cleanly to browser Web Speech APIs (`browser_speech_synthesis`) and interactive `VisualStage` animations. A visible **DEMO MODE** badge appears in the navbar, and `GET /health/ready` reports `"demo_mode": true` and `"ai_provider_configured": false`.

---

## Optional API Configuration

To enable cloud LLMs (OpenRouter / OpenAI / Gemini), ElevenLabs neural TTS/STT, or HyperFrames MP4 explainer video rendering:

```bash
cp .env.example .env
```

Edit `.env` with your optional keys (`OPENAI_API_KEY`, `OPENAI_BASE_URL`, `GEMINI_API_KEY`, `ELEVENLABS_API_KEY`, `SARVAM_API_KEY`) and set a strong `JWT_SECRET` for production deployments, then run `docker compose up --build`.

---

## Local Development Setup

### 1. Backend (FastAPI)

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

# Example local database URL (SQLite for quick local dev, or local PostgreSQL)
export DATABASE_URL="sqlite+aiosqlite:///./shiksha_local.db"
export JWT_SECRET="local-dev-secret-key-at-least-32-chars"

# Run migrations (for PostgreSQL) or create tables, then start server:
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

Run backend tests:

```bash
cd backend
.venv/bin/pytest -v
```

### 2. Frontend (Next.js)

```bash
cd frontend
npm install
export NEXT_PUBLIC_API_URL="http://localhost:8000"
npm run dev
```

Open `http://localhost:3000` in Chrome or Edge for full Web Speech API voice recognition and synthesis support.

Run frontend checks:

```bash
cd frontend
npm run typecheck
npm run build
```

Run Playwright E2E tests (with backend running on `:8000` and frontend on `:3000`):

```bash
cd frontend
npx playwright test
```

---

## Environment Variables

| Variable | Description | Default / Example |
|---|---|---|
| `POSTGRES_USER` | PostgreSQL user | `shiksha` |
| `POSTGRES_PASSWORD` | PostgreSQL password | `replace_with_strong_db_password` |
| `POSTGRES_DB` | PostgreSQL database name | `shiksha_ai` |
| `DATABASE_URL` | Async SQLAlchemy connection string | `postgresql+asyncpg://shiksha:...@postgres:5432/shiksha_ai` |
| `JWT_SECRET` | Secret key for signing student session JWTs | `replace_with_at_least_32_char_random_secret_key` |
| `CORS_ORIGINS` | Comma-separated allowed frontend origins | `http://localhost:3000,http://127.0.0.1:3000` |
| `NEXT_PUBLIC_API_URL` | Browser-facing FastAPI base URL | `http://localhost:8000` |
| `INTERNAL_API_URL` | Container-to-container FastAPI URL for Next.js SSR | `http://backend:8000` |
| `AI_PROVIDER` | `auto`, `gemini`, `openai`, `ollama`, or `local` | `auto` |
| `GEMINI_API_KEY` | Optional Google Gemini API key | *(empty -> local dynamic STEM/SymPy engine)* |
| `OPENAI_API_KEY` | Optional OpenAI API key (LLM + Whisper + TTS) | *(empty -> local fallback)* |
| `OPENAI_BASE_URL` | Optional OpenAI-compatible gateway URL | *(optional)* |
| `OLLAMA_BASE_URL` | Optional local Ollama endpoint (e.g. `http://localhost:11434`) | *(optional)* |
| `TTS_PROVIDER` | `auto`, `openai`, `elevenlabs`, `sarvam`, or `browser` | `auto` |
| `ELEVENLABS_API_KEY` | Optional ElevenLabs neural TTS key | *(optional)* |
| `SARVAM_API_KEY` | Optional Sarvam AI Indian Hindi/English neural TTS key | *(optional)* |
| `LOCAL_STT_ENABLED` | Enable local offline `faster-whisper` STT | `true` |

---

## API Documentation

Interactive OpenAPI docs are available at `http://localhost:8000/docs` when running the backend.

### Core Endpoints

- **Health**:
  - `GET /health/live` — Process liveness check
  - `GET /health/ready` — Database connectivity & AI provider status
- **Authentication & Onboarding**:
  - `POST /api/v1/auth/register` — Create student account
  - `POST /api/v1/auth/login` — Sign in student (sets `HttpOnly` cookie + returns JWT)
  - `POST /api/v1/auth/demo` — Start/resume persisted demo student (`Aarav Sharma`, Class 7)
  - `GET /api/v1/auth/me` — Get current student profile
  - `PUT /api/v1/auth/onboarding` — Update class (6–8), language (`en`/`hi`/`hinglish`), subjects
- **AI Teaching & Evaluation**:
  - `POST /api/v1/teach/ask` — Ask a question, detect language, return explanation + synced `visual_plan` + `check_question`
  - `POST /api/v1/teach/followup` — Adapt explanation (`simple`, `hindi`, `example`, `another_animation`, `step_by_step`)
  - `POST /api/v1/teach/evaluate` — Evaluate student's spoken/typed check answer & identify missing concepts
  - `WS /api/v1/ws/tutor?token=<jwt>` — Bidirectional streaming tutor with `narration_cue` events and `barge_in` cancellation
- **Voice AI**:
  - `POST /api/v1/voice/detect-language` — Detect English, Hindi, or Hinglish
  - `POST /api/v1/voice/transcribe` — In-memory audio transcription (Whisper / Gemini, never saved to disk)
  - `POST /api/v1/voice/synthesize` — Speech synthesis (OpenAI TTS or browser `SpeechSynthesis` cue)
- **Quizzes & Dashboard**:
  - `POST /api/v1/quiz/generate` — Generate Class 6–8 NCERT quiz
  - `POST /api/v1/quiz/submit` — Grade quiz, update mastery, persist attempt
  - `GET /api/v1/dashboard/summary` — Student metrics, recent lessons, quiz scores, strong/weak topics, recommendations
  - `GET /api/v1/dashboard/curriculum` — List available NCERT topics and starter prompts

---

## Demo Walkthrough (Hackathon Presentation)

1. Open `http://localhost:3000` and click **Enter AI Classroom** (or **Try Voice Lesson: Photosynthesis**).
2. On `/classroom`, click **Speak Question** and say *"Explain photosynthesis in Hindi"* (or click the starter chip).
3. Watch the **Photosynthesis** SVG animation highlight **Sunlight -> Roots Water -> CO₂ Stomata -> Glucose -> Oxygen Release** in sync with the Hindi voice narration.
4. Click **Interrupt & Pause** mid-narration to demonstrate voice barge-in, or click **Explain in simple words** / **Show another animation**.
5. Answer the teacher's check question (*"Sunlight, water, and CO₂ make glucose and oxygen"*) via voice or text to see conceptual feedback and missing-concept detection.
6. Click **Practice Quiz**, answer the 4 questions, and submit to update topic mastery.
7. Open **Progress** (`/dashboard`) to view persisted lessons, quiz scores, strong/weak topics, and recommended next lessons.

---

## Troubleshooting

- **Microphone / Web Speech API unavailable**: Browser `SpeechRecognition` requires Chrome/Edge on `http://localhost:3000` or `https://`. If your browser lacks it, configure `OPENAI_API_KEY` or `GEMINI_API_KEY` for server STT, or use the built-in text input fallback.
- **No sound during AI narration**: Check browser tab mute settings or click **Replay Narration** after interacting with the page (browsers block autoplay audio before the first user click).
- **Database connection error on local start**: Verify `DATABASE_URL` matches your running PostgreSQL credentials, or use `docker compose up --build` to run the full PostgreSQL + Alembic + FastAPI + Next.js stack automatically.

---

## Known Limitations

- **Demo Mode vs. Live AI / Neural Voice**: Without API keys, the platform uses its built-in NCERT Class 6–8 dynamic engine and browser `SpeechRecognition` / `speechSynthesis` APIs (best supported in Chrome/Edge).
- **HyperFrames MP4 Video Rendering**: Server-side MP4 rendering requires a configured neural TTS key (e.g., `ELEVENLABS_API_KEY`), FFmpeg/FFprobe, and headless Chrome; in Demo Mode without keys, the classroom uses interactive `VisualStage` animations instead.
- **Production Secrets**: `docker-compose.yml` provides a development default for `JWT_SECRET` so judges can start the demo with one command; production deployments must set a strong random `JWT_SECRET` and `POSTGRES_PASSWORD`.
