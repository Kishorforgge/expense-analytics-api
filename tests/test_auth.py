import pytest


@pytest.mark.asyncio
async def test_register_user(client):
    response = await client.post(
        "/auth/register",
        json={
            "name": "Test User",
            "email": "pytest@example.com",
            "password": "Test@12345"
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["name"] == "Test User"
    assert data["email"] == "pytest@example.com"
    assert "hashed_password" not in data

@pytest.mark.asyncio
async def test_duplicate_registration(client):
    user_data = {
        "name": "Test User",
        "email": "duplicate@example.com",
        "password": "Test@12345"
    }

    first_response = await client.post(
        "/auth/register", json=user_data
    )

    second_response = await client.post(
        "/auth/register", json=user_data
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 409

@pytest.mark.asyncio
async def test_login_user(client):
    await client.post(
        "/auth/register",
        json={
            "name": "Login User",
            "email": "login@example.com",
            "password": "Test@12345"
        }
    )

    response = await client.post(
        "/auth/login",
        data={
            "username": "login@example.com",
            "password": "Test@12345"
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"