import pytest
from decimal import Decimal
from app.main import app
from app.core.redis import get_redis


@pytest.mark.asyncio
async def test_analytics_endpoints(client):
    # Register user
    await client.post(
        "/auth/register",
        json={
            "name": "Analytics User",
            "email": "analytics@example.com",
            "password": "Test@12345"
        }
    )

    # Login
    login_response = await client.post(
        "/auth/login",
        data={
            "username": "analytics@example.com",
            "password": "Test@12345"
        }
    )

    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Create categories
    food = await client.post(
        "/categories/",
        json={"name": "Food"},
        headers=headers
    )

    travel = await client.post(
        "/categories/",
        json={"name": "Travel"},
        headers=headers
    )

    food_id = food.json()["id"]
    travel_id = travel.json()["id"]

    # Create three expenses
    expenses = [
        (food_id, "100.00", "Breakfast"),
        (food_id, "200.00", "Lunch"),
        (travel_id, "300.00", "Bus"),
    ]

    for category_id, amount, description in expenses:
        response = await client.post(
            "/expenses/",
            json={
                "category_id": category_id,
                "amount": amount,
                "description": description,
                "expense_date": "2026-12-04"
            },
            headers=headers
        )
        assert response.status_code == 201

    # Test summary
    summary = await client.get(
        "/analytics/summary",
        headers=headers
    )

    assert summary.status_code == 200

    summary_data = summary.json()

    assert summary_data["total_expenses"] == 3
    assert Decimal(summary_data["total_spent"]) == Decimal("600.00")
    assert Decimal(summary_data["average_expense"]) == Decimal("200.00")
    assert Decimal(summary_data["highest_expense"]) == Decimal("300.00")

    # Test category breakdown
    breakdown = await client.get(
        "/analytics/category-breakdown",
        headers=headers
    )

    assert breakdown.status_code == 200

    categories = {
        item["category"]: item
        for item in breakdown.json()
    }

    assert Decimal(categories["Food"]["total_spent"]) == Decimal("300.00")
    assert categories["Food"]["transaction_count"] == 2

    assert Decimal(categories["Travel"]["total_spent"]) == Decimal("300.00")
    assert categories["Travel"]["transaction_count"] == 1

    # Test monthly trends
    trends = await client.get(
        "/analytics/monthly-trends",
        headers=headers
    )

    assert trends.status_code == 200

    trend = trends.json()[0]

    assert trend["year"] == 2026
    assert trend["month"] == 12
    assert Decimal(trend["total_spent"]) == Decimal("600.00")
    assert trend["transaction_count"] == 3

@pytest.mark.asyncio
async def test_summary_is_cached(client):
    # Register a user
    register_response = await client.post(
        "/auth/register",
        json={
            "name": "Cache Tester",
            "email": "cachetest@example.com",
            "password": "password123"
        }
    )
    assert register_response.status_code == 201

    # Login
    login_response = await client.post(
        "/auth/login",
        data={
            "username": "cachetest@example.com",
            "password": "password123"
        }
    )
    token = login_response.json()["access_token"]

    headers = {"Authorization": f"Bearer {token}"}

    # First request: cache miss, calculate from database
    first_response = await client.get(
        "/analytics/summary",
        headers=headers
    )
    assert first_response.status_code == 200

    # Second request: cache hit
    second_response = await client.get(
        "/analytics/summary",
        headers=headers
    )
    assert second_response.status_code == 200

    assert first_response.json() == second_response.json()
    # Get the fake Redis instance used by the test
    fake_redis = await app.dependency_overrides[get_redis]()

    # Verify that the summary is stored in Redis
    user_id = register_response.json()["id"]
    cache_key = f"analytics:summary:user:{user_id}"

    cached_data = await fake_redis.get(cache_key)

    assert cached_data is not None

@pytest.mark.asyncio
async def test_creating_expense_invalidates_summary_cache(client):
    # Register user
    await client.post(
        "/auth/register",
        json={
            "name": "Invalidation Tester",
            "email": "invalidate@example.com",
            "password": "password123"
        }
    )

    # Login
    login_response = await client.post(
        "/auth/login",
        data={
            "username": "invalidate@example.com",
            "password": "password123"
        }
    )

    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Create a category
    category_response = await client.post(
        "/categories/",
        json={"name": "Food"},
        headers=headers
    )
    category_id = category_response.json()["id"]

    # First summary request creates the cache
    await client.get("/analytics/summary", headers=headers)

    # Get fake Redis instance
    fake_redis = await app.dependency_overrides[get_redis]()
    user_id = login_response.json().get("user_id")

    # Get user ID from the registered account
    register_response = await client.get("/auth/me", headers=headers)
    user_id = register_response.json()["id"]

    cache_key = f"analytics:summary:user:{user_id}"

    assert await fake_redis.exists(cache_key) == 1

    # Create an expense
    expense_response = await client.post(
        "/expenses/",
        json={
            "category_id": category_id,
            "amount": 500,
            "description": "Lunch",
            "expense_date": "2026-12-04"
        },
        headers=headers
    )

    assert expense_response.status_code == 201

    # Verify cache was deleted
    assert await fake_redis.exists(cache_key) == 0

@pytest.mark.asyncio
async def test_updating_expense_invalidates_summary_cache(client):
    # Register and login
    await client.post(
        "/auth/register",
        json={
            "name": "Patch Tester",
            "email": "patchtest@example.com",
            "password": "password123"
        }
    )

    login_response = await client.post(
        "/auth/login",
        data={
            "username": "patchtest@example.com",
            "password": "password123"
        }
    )

    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Create category
    category_response = await client.post(
        "/categories/",
        json={"name": "Food"},
        headers=headers
    )
    category_id = category_response.json()["id"]

    # Create expense
    expense_response = await client.post(
        "/expenses/",
        json={
            "category_id": category_id,
            "amount": 500,
            "description": "Lunch",
            "expense_date": "2026-12-04"
        },
        headers=headers
    )
    expense_id = expense_response.json()["id"]

    # Get user ID
    user_response = await client.get("/auth/me", headers=headers)
    user_id = user_response.json()["id"]

    fake_redis = await app.dependency_overrides[get_redis]()
    cache_key = f"analytics:summary:user:{user_id}"

    # Populate cache
    await client.get("/analytics/summary", headers=headers)
    assert await fake_redis.exists(cache_key) == 1

    # Update expense
    update_response = await client.patch(
        f"/expenses/{expense_id}",
        json={"amount": 700},
        headers=headers
    )

    assert update_response.status_code == 200

    # Verify cache invalidation
    assert await fake_redis.exists(cache_key) == 0

@pytest.mark.asyncio
async def test_deleting_expense_invalidates_summary_cache(client):
    # Register user
    await client.post(
        "/auth/register",
        json={
            "name": "Delete Tester",
            "email": "deletetest@example.com",
            "password": "password123"
        }
    )

    # Login
    login_response = await client.post(
        "/auth/login",
        data={
            "username": "deletetest@example.com",
            "password": "password123"
        }
    )

    headers = {
        "Authorization": f"Bearer {login_response.json()['access_token']}"
    }

    # Create category
    category_response = await client.post(
        "/categories/",
        json={"name": "Food"},
        headers=headers
    )
    category_id = category_response.json()["id"]

    # Create expense
    expense_response = await client.post(
        "/expenses/",
        json={
            "category_id": category_id,
            "amount": 500,
            "description": "Lunch",
            "expense_date": "2026-12-04"
        },
        headers=headers
    )
    expense_id = expense_response.json()["id"]

    # Get user ID
    user_response = await client.get("/auth/me", headers=headers)
    user_id = user_response.json()["id"]

    fake_redis = await app.dependency_overrides[get_redis]()
    cache_key = f"analytics:summary:user:{user_id}"

    # Populate cache
    await client.get("/analytics/summary", headers=headers)
    assert await fake_redis.exists(cache_key) == 1

    # Delete expense
    delete_response = await client.delete(
        f"/expenses/{expense_id}",
        headers=headers
    )

    assert delete_response.status_code == 204

    # Verify cache was invalidated
    assert await fake_redis.exists(cache_key) == 0

@pytest.mark.asyncio
async def test_category_breakdown_is_cached(client):
    await client.post(
        "/auth/register",
        json={
            "name": "Category Tester",
            "email": "categorycache@example.com",
            "password": "password123"
        }
    )

    login_response = await client.post(
        "/auth/login",
        data={
            "username": "categorycache@example.com",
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
        "/analytics/category-breakdown",
        headers=headers
    )

    second_response = await client.get(
        "/analytics/category-breakdown",
        headers=headers
    )

    assert first_response.status_code == 200
    assert first_response.json() == second_response.json()

    user_response = await client.get("/auth/me", headers=headers)
    user_id = user_response.json()["id"]

    fake_redis = await app.dependency_overrides[get_redis]()

    cache_key = f"analytics:category-breakdown:user:{user_id}"

    assert await fake_redis.exists(cache_key) == 1

@pytest.mark.asyncio
async def test_monthly_trends_is_cached(client):
    # Register user
    await client.post(
        "/auth/register",
        json={
            "name": "Monthly Tester",
            "email": "monthlycache@example.com",
            "password": "password123"
        }
    )

    # Login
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

    # Create category
    category_response = await client.post(
        "/categories/",
        json={"name": "Food"},
        headers=headers
    )
    category_id = category_response.json()["id"]

    # Create expense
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

    # Request monthly trends twice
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

    # Verify cache key exists
    user_response = await client.get("/auth/me", headers=headers)
    user_id = user_response.json()["id"]

    fake_redis = await app.dependency_overrides[get_redis]()

    cache_key = f"analytics:monthly-trends:user:{user_id}"

    assert await fake_redis.exists(cache_key) == 1

@pytest.mark.asyncio
async def test_all_analytics_caches_are_invalidated(client):
    # Register and login
    await client.post(
        "/auth/register",
        json={
            "name": "Cache Invalidation Tester",
            "email": "allcache@example.com",
            "password": "password123"
        }
    )

    login_response = await client.post(
        "/auth/login",
        data={
            "username": "allcache@example.com",
            "password": "password123"
        }
    )

    headers = {
        "Authorization": f"Bearer {login_response.json()['access_token']}"
    }

    user_response = await client.get("/auth/me", headers=headers)
    user_id = user_response.json()["id"]

    fake_redis = await app.dependency_overrides[get_redis]()

    cache_keys = [
        f"analytics:summary:user:{user_id}",
        f"analytics:category-breakdown:user:{user_id}",
        f"analytics:monthly-trends:user:{user_id}"
    ]

    # Create category and expense
    category_response = await client.post(
        "/categories/",
        json={"name": "Food"},
        headers=headers
    )
    category_id = category_response.json()["id"]

    expense_response = await client.post(
        "/expenses/",
        json={
            "category_id": category_id,
            "amount": 500,
            "description": "Lunch",
            "expense_date": "2026-12-04"
        },
        headers=headers
    )
    expense_id = expense_response.json()["id"]

    # Populate all three caches
    for endpoint in [
        "/analytics/summary",
        "/analytics/category-breakdown",
        "/analytics/monthly-trends"
    ]:
        response = await client.get(endpoint, headers=headers)
        assert response.status_code == 200

    # Verify all three keys exist
    for key in cache_keys:
        assert await fake_redis.exists(key) == 1

    # Update expense
    update_response = await client.patch(
        f"/expenses/{expense_id}",
        json={"amount": 700},
        headers=headers
    )
    assert update_response.status_code == 200

    # Verify all three keys were deleted
    for key in cache_keys:
        assert await fake_redis.exists(key) == 0
@pytest.mark.asyncio
async def test_monthly_trends_is_cached(client):
    # Register user
    await client.post(
        "/auth/register",
        json={
            "name": "Monthly Tester",
            "email": "monthlycache@example.com",
            "password": "password123"
        }
    )

    # Login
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

    # Create category
    category_response = await client.post(
        "/categories/",
        json={"name": "Food"},
        headers=headers
    )

    category_id = category_response.json()["id"]

    # Create expense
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

    # Call monthly trends twice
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

    # Verify Redis key exists
    user_response = await client.get("/auth/me", headers=headers)
    user_id = user_response.json()["id"]

    fake_redis = await app.dependency_overrides[get_redis]()

    cache_key = f"analytics:monthly-trends:user:{user_id}"

    assert await fake_redis.exists(cache_key) == 1