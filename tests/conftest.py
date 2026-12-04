import pytest_asyncio
import pytest
import fakeredis.aioredis
from app.core.redis import get_redis
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import (
    create_async_engine,
    async_sessionmaker,
    AsyncSession,
)

from app.main import app
from app.core.config import settings
from app.database.base import Base
from app.database.session import get_db
from app.models import User, Category, Expense


@pytest_asyncio.fixture
async def test_engine():
    if not settings.TEST_DATABASE_URL:
        raise RuntimeError("TEST_DATABASE_URL is not configured")

    engine = create_async_engine(settings.TEST_DATABASE_URL)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield engine

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

    await engine.dispose()


@pytest_asyncio.fixture
async def client(test_engine):
    TestingSessionLocal = async_sessionmaker(
        bind=test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    async def override_get_db():
        async with TestingSessionLocal() as session:
            yield session

    fake_redis = fakeredis.aioredis.FakeRedis(decode_responses=True)

    async def override_get_redis():
        return fake_redis

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_redis] = override_get_redis

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test"
    ) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    await fake_redis.aclose()

@pytest.mark.asyncio
async def test_monthly_trends_is_cached(client):
    await client.post(
        "/auth/register",
        json={
            "name": "Monthly Tester",
            "email": "monthlycache@example.com",
            "password": "password123"
        }
    )

    login_response = await client.post(
        "/auth/login",
        data={
            "username": "monthlycache@example.com",
            "password": "password123"
        }
    )

    headers = {
        "Authorization": f"Bearer {login_response.json()['access_token']}"
    }

    category_response = await client.post(
        "/categories/",
        json={"name": "Food"},
        headers=headers
    )

    category_id = category_response.json()["id"]

    await client.post(
        "/expenses/",
        json={
            "category_id": category_id,
            "amount": 500,
            "description": "Lunch",
            "expense_date": "2026-12-04"
        },
        headers=headers
    )

    first_response = await client.get(
        "/analytics/monthly-trends",
        headers=headers
    )

    second_response = await client.get(
        "/analytics/monthly-trends",
        headers=headers
    )

    assert first_response.status_code == 200
    assert first_response.json() == second_response.json()

    user_response = await client.get("/auth/me", headers=headers)
    user_id = user_response.json()["id"]

    fake_redis = await app.dependency_overrides[get_redis]()

    cache_key = f"analytics:monthly-trends:user:{user_id}"

    assert await fake_redis.exists(cache_key) == 1