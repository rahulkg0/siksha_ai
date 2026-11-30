from __future__ import annotations

import os
from typing import AsyncGenerator

import pytest
import pytest_asyncio
from fastapi.testclient import TestClient
from httpx import ASGITransport, AsyncClient

# Configure isolated test environment before importing app modules
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///./test_shiksha.db"
os.environ["JWT_SECRET"] = "test-secret-key-for-shiksha-ai-pytest-only-32chars"
os.environ["AI_PROVIDER"] = "local"
os.environ["TTS_PROVIDER"] = "browser"
os.environ["ELEVENLABS_API_KEY"] = ""
os.environ["OPENAI_API_KEY"] = ""
os.environ["GEMINI_API_KEY"] = ""
os.environ["LOCAL_STT_ENABLED"] = "false"
os.environ["RATE_LIMIT_REQUESTS_PER_MINUTE"] = "500"
os.environ["AI_RATE_LIMIT_PER_MINUTE"] = "200"

from app.core.config import get_settings  # noqa: E402
from app.core.security import rate_limiter  # noqa: E402
from app.db.base import Base  # noqa: E402
from app.db.session import dispose_engine, get_engine  # noqa: E402
from app.main import create_app  # noqa: E402


@pytest_asyncio.fixture(scope="function")
async def app_instance():
    get_settings.cache_clear()
    rate_limiter.reset()
    await dispose_engine()

    engine = get_engine()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

    app = create_app()
    yield app

    await dispose_engine()
    if os.path.exists("test_shiksha.db"):
        os.remove("test_shiksha.db")


@pytest_asyncio.fixture
async def client(app_instance) -> AsyncGenerator[AsyncClient, None]:
    transport = ASGITransport(app=app_instance)
    async with AsyncClient(transport=transport, base_url="http://testserver") as ac:
        yield ac


@pytest.fixture
def sync_client(app_instance) -> TestClient:
    return TestClient(app_instance)
