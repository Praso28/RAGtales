import os
import tempfile

# Configure settings before the app is imported.
_db_dir = tempfile.mkdtemp()
os.environ.setdefault("DATABASE_URL", f"sqlite+aiosqlite:///{_db_dir}/test.db")
os.environ.setdefault("SECRET_KEY", "test-secret-key-that-is-long-enough-1234567890")
os.environ.setdefault("ENVIRONMENT", "test")
os.environ.pop("RENDER", None)

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from app.core.database import engine
from app.main import app
from app.models.base import Base
from app.models import project as _models  # noqa: F401  (registers models on Base.metadata)


@pytest_asyncio.fixture
async def client():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c


async def register_and_login(client, username="alice", password="correct-horse-battery"):
    r = await client.post("/api/v1/auth/register", json={"username": username, "password": password})
    assert r.status_code == 200, r.text
    r = await client.post("/api/v1/auth/token", json={"username": username, "password": password})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture
def auth():
    return register_and_login
