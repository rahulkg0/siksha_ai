---
name: fastapi-backend
description: >-
  Builds the Shiksha AI Python FastAPI backend including REST APIs, real-time
  WebSocket voice/tutoring sessions, PostgreSQL persistence, Alembic migrations,
  authentication, Pydantic validation, and structured error handling. Use when
  implementing API endpoints, database models, WebSocket handlers, or backend
  services.
---

# FastAPI Backend — Shiksha AI

Engineering standards for the Shiksha AI Python FastAPI service powering REST
APIs (curriculum, student progress, quizzes, auth) and low-latency WebSocket
pipelines (audio streaming, LLM tutoring, visual cue events).

## Pre-Flight Inspection

Before modifying backend code:

1. Inspect `pyproject.toml` / `requirements.txt`, `alembic.ini`, and existing
   `app/` module layout (`routers`, `services`, `models`, `schemas`, `core`).
2. Inspect existing database session setup (async SQLAlchemy / `asyncpg` or
   `psycopg`) and `docker-compose.yml` environment variables.
3. Align WebSocket and REST JSON schemas with `nextjs-frontend`,
   `voice-ai-engineering`, and `ai-teaching-engine`.

## Implementation Standards

### FastAPI Architecture & Lifecycle
- Keep routers thin: route handlers validate input, inject dependencies
  (`Depends`), call service-layer functions, and map domain errors to HTTP
  responses.
- Manage shared async resources (DB connection pool, HTTP clients for LLM/STT/TTS,
  Redis if used) in FastAPI `lifespan` context managers—never at module import
  time without cleanup.
- Use `async def` consistently for I/O-bound routes and never call blocking
  synchronous SDKs or `time.sleep` inside the event loop (offload CPU/sync work
  via `asyncio.to_thread` if unavoidable).

### REST APIs, Validation & Error Handling
- Define strict **Pydantic v2** request and response schemas with explicit field
  constraints (`min_length`, `max_length`, `Literal` enums for `class_level: 6|7|8`,
  `language: en|hi|hinglish`). Never return raw ORM models directly.
- Standardize error responses (consistent JSON envelope with `code`, `message`,
  and `request_id`) via global exception handlers—never leak stack traces, SQL
  queries, or provider secrets in production responses.
- Expose `/health/live` (process alive) and `/health/ready` (verifies PostgreSQL
  connectivity) for Docker/orchestrator health checks.

### WebSockets (Voice & Tutoring Streams)
- Authenticate WebSocket connections during handshake (validated session/JWT
  token before accepting or immediately closing with `1008 Policy Violation`).
- Enforce explicit message schemas, maximum frame sizes, heartbeat/idle
  timeouts, and clean cancellation (`asyncio.CancelledError` handling) on
  `barge_in` or client disconnect so upstream STT/LLM/TTS tasks terminate.

### PostgreSQL & Migrations
- Use **SQLAlchemy 2.x** typed ORM models with explicit foreign keys, indexes on
  high-query columns (`student_id`, `topic_id`, `session_id`, `created_at`),
  and UTC timezone-aware timestamps (`DateTime(timezone=True)`).
- Manage every schema change through **Alembic migrations** (`alembic revision
  --autogenerate` followed by manual review of diffs). Never mutate tables via
  `Base.metadata.create_all()` in production code.
- Use parameterized ORM/SQL queries exclusively—never string-format user input
  into SQL.

### Authentication & Student Data Security
- Hash passwords/PINs with `argon2` or `bcrypt` (via `pwdlib`/`passlib`) and
  sign tokens with short-lived access + refresh rotation stored in `HttpOnly`,
  `Secure`, `SameSite=Lax` cookies.
- Enforce strict authorization checks so a student/parent account can access
  only their own sessions, progress, and quiz attempts (prevent IDOR).
- Configure strict CORS allowlists from environment settings (no `*` wildcard
  with `allow_credentials=True`).
- Rate-limit auth and expensive AI/voice endpoints; scrub PII from structured
  application logs.

## Practical Workflow

1. **Model data & schemas**: Add or update SQLAlchemy models and generate/review
   an Alembic migration.
2. **Build service layer**: Implement business logic with explicit typed errors
   and external-call timeouts/retries.
3. **Expose REST / WebSocket routes**: Wire Pydantic v2 schemas, auth/ownership
   dependencies, and clean disconnect cancellation.
4. **Verify**: Run migrations forward/backward cleanly in test DB, check OpenAPI
   schema generation, and execute `pytest` integration tests.

## Validation Checklist

- [ ] All endpoints use strict Pydantic v2 schemas and return typed DTOs (no raw
      ORM exposure or leaked stack traces).
- [ ] Database schema changes have reviewed Alembic migrations (`upgrade` and
      `downgrade`).
- [ ] Auth & ownership checks protect all student progress, quiz, and WebSocket
      endpoints (no IDOR, no wildcard CORS with credentials).
- [ ] Blocking I/O is absent from async event loops; external AI/voice calls have
      timeouts and clean cancellation on `barge_in`/disconnect.
- [ ] `/health/live` and `/health/ready` return accurate status codes.
- [ ] No secrets or student PII are hardcoded or logged.
