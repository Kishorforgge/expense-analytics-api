import pytest


@pytest.mark.asyncio
async def test_create_expense(client):
    # Register user
    await client.post(
        "/auth/register",
        json={
            "name": "Expense User",
            "email": "expense@example.com",
            "password": "Test@12345"
        }
    )

    # Login
    login_response = await client.post(
        "/auth/login",
        data={
            "username": "expense@example.com",
            "password": "Test@12345"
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
    response = await client.post(
        "/expenses/",
        json={
            "category_id": category_id,
            "amount": "250.00",
            "description": "Lunch",
            "expense_date": "2026-12-04"
        },
        headers=headers
    )

    assert response.status_code == 201
    assert response.json()["amount"] == "250.00"
    assert response.json()["description"] == "Lunch"

@pytest.mark.asyncio
async def test_user_cannot_access_another_users_expense(client):
    # Register User A
    await client.post(
        "/auth/register",
        json={
            "name": "User A",
            "email": "usera@example.com",
            "password": "Test@12345"
        }
    )

    # Login User A
    login_a = await client.post(
        "/auth/login",
        data={
            "username": "usera@example.com",
            "password": "Test@12345"
        }
    )

    token_a = login_a.json()["access_token"]
    headers_a = {"Authorization": f"Bearer {token_a}"}

    # Create category for User A
    category = await client.post(
        "/categories/",
        json={"name": "Food"},
        headers=headers_a
    )

    category_id = category.json()["id"]

    # Create expense for User A
    expense = await client.post(
        "/expenses/",
        json={
            "category_id": category_id,
            "amount": "500.00",
            "description": "Dinner",
            "expense_date": "2026-12-04"
        },
        headers=headers_a
    )

    expense_id = expense.json()["id"]

    # Register User B
    await client.post(
        "/auth/register",
        json={
            "name": "User B",
            "email": "userb@example.com",
            "password": "Test@12345"
        }
    )

    # Login User B
    login_b = await client.post(
        "/auth/login",
        data={
            "username": "userb@example.com",
            "password": "Test@12345"
        }
    )

    token_b = login_b.json()["access_token"]
    headers_b = {"Authorization": f"Bearer {token_b}"}

    # User B tries to access User A's expense
    response = await client.get(
        f"/expenses/{expense_id}",
        headers=headers_b
    )

    assert response.status_code == 404