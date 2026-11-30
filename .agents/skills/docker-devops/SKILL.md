---
name: docker-devops
description: >-
  Containerizes and deploys Shiksha AI using multi-stage Dockerfiles, Docker
  Compose, isolated container networks, health checks, persistent PostgreSQL
  volumes, and environment configuration. Use when authoring or updating
  Dockerfiles, Compose stacks, reverse proxies, deployment manifests, or runtime
  env templates.
---

# Docker & DevOps — Shiksha AI

Containerization, local orchestration, and production deployment standards for
Shiksha AI's multi-service architecture (Next.js frontend, FastAPI backend,
PostgreSQL database, and optional reverse proxy/cache).

## Pre-Flight Inspection

Before writing or editing Docker/deployment files:

1. Inspect existing `Dockerfile*`, `docker-compose*.yml`, `.dockerignore`, and
   `.env.example` files in the repository.
2. Check frontend (`next.config.*` for `output: 'standalone'`) and backend
   (`pyproject.toml`, Alembic entrypoint, uvicorn/gunicorn command) so container
   builds match actual application entrypoints.

## Implementation Standards

### Multi-Stage Dockerfiles
- **Next.js frontend**: Use a 3-stage build (`deps` -> `builder` -> `runner`)
  on pinned Node LTS Alpine/Slim base images with Next.js `output: 'standalone'`
  to keep runtime images minimal.
- **FastAPI backend**: Use a 2-stage build (`builder` installing wheels/venv ->
  slim `runner` copying only runtime site-packages and app code) on a pinned
  Python base image; avoid shipping compilers (`gcc`, `build-essential`) in the
  final runtime stage.
- Maintain strict `.dockerignore` files excluding `.git`, `node_modules`,
  `.next`, `__pycache__`, `.venv`, `.env*`, and test artifacts.
- Run every application container as a **non-root user** (`USER appuser` /
  `nextjs`) with minimal filesystem write permissions.

### Docker Compose & Container Networking
- Define explicit bridge networks (e.g., `frontend_net`, `backend_net`) so the
  PostgreSQL container is reachable only by the backend/migration service and
  not exposed to public ingress in production.
- Never publish PostgreSQL port `5432` to `0.0.0.0` in production Compose files
  (bind to `127.0.0.1` in dev overrides only if local tooling needs it).
- Configure `depends_on` with `condition: service_healthy` so the backend waits
  for PostgreSQL readiness (`pg_isready`) and the frontend waits for backend
  readiness.
- Run database migrations via a dedicated one-shot migration step or controlled
  entrypoint (`alembic upgrade head`) rather than racing multiple workers.

### Persistent Volumes & Environment Variables
- Store PostgreSQL data in a named persistent volume (`pgdata:/var/lib/postgresql/data`)
  and document backup/restore procedures (`pg_dump`).
- Commit `.env.example` documenting every required variable (`DATABASE_URL`,
  `POSTGRES_USER`, `POSTGRES_PASSWORD`, `JWT_SECRET`, STT/TTS/LLM API keys,
  `NEXT_PUBLIC_API_URL`, `CORS_ORIGINS`), while keeping real `.env` files
  `.gitignore`d and never baked into image `ENV`/`ARG` layers.
- Never pass secrets in Dockerfile `ARG` or `ENV` instructions where they
  persist in image layer history.

### Health Checks & Production Readiness
- Define `HEALTHCHECK` instructions or Compose `healthcheck` blocks for every
  service (`pg_isready` for Postgres, `/health/ready` for FastAPI, HTTP probe
  for Next.js).
- Enable proper WebSocket upgrade headers (`Upgrade`, `Connection`, extended read
  timeouts) in any reverse proxy (Nginx/Caddy/Traefik) fronting FastAPI voice
  streams.
- Use structured JSON logging to `stdout`/`stderr`, log rotation limits in
  Compose (`json-file` `max-size`/`max-file`), and resource limits
  (`mem_limit`/reservations) in production configs.

## Practical Workflow

1. **Audit build inputs**: Verify `next.config.*` standalone mode, backend start
   command, and required system libraries.
2. **Write `.dockerignore` & Dockerfiles**: Author pinned, non-root, multi-stage
   Dockerfiles for frontend and backend.
3. **Configure Compose**: Wire networks, named Postgres volume, `.env.example`,
   health checks, and `service_healthy` startup ordering; separate `dev` vs `prod`
   overrides cleanly.
4. **Validate stack**: Build images without cache, verify health checks turn
   `healthy`, test WebSocket upgrades through the proxy, and confirm DB data
   survives `docker compose down && docker compose up` (without `-v`).

## Validation Checklist

- [ ] Dockerfiles use pinned base tags, multi-stage builds, `.dockerignore`, and
      non-root runtime users.
- [ ] No secrets or `.env` files are copied into images or committed to git.
- [ ] PostgreSQL uses a named persistent volume and is isolated on an internal
      backend network.
- [ ] All services define working health checks and `condition: service_healthy`
      dependencies.
- [ ] Reverse proxy / Compose config preserves WebSocket upgrades for voice
      streaming.
- [ ] `docker compose config` passes cleanly and cold startup + persistence checks
      succeed.
