import pytest
from httpx import AsyncClient


@pytest.mark.api
async def test_register_endpoint_success(client: AsyncClient):
    payload = {
        "email": "api_test@example.com",
        "password": "secure_password",
        "full_name": "API Tester"
    }
    response = await client.post("/api/register", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "api_test@example.com"
    assert data["full_name"] == "API Tester"
    assert "password" not in data


@pytest.mark.api
async def test_register_endpoint_duplicate_email(client: AsyncClient):
    payload = {
        "email": "api_dup@example.com",
        "password": "password123",
        "full_name": "Original User"
    }
    # Initial register
    res1 = await client.post("/api/register", json=payload)
    assert res1.status_code == 200

    # Try again with same email
    res2 = await client.post("/api/register", json=payload)
    assert res2.status_code == 400
    assert res2.json()["detail"] == "Email already registered"


@pytest.mark.api
async def test_login_endpoint_success(client: AsyncClient):
    # First, register the user
    reg_payload = {
        "email": "login_test@example.com",
        "password": "password123",
        "full_name": "Login Tester"
    }
    await client.post("/api/register", json=reg_payload)

    # Attempt login
    login_payload = {
        "email": "login_test@example.com",
        "password": "password123"
    }
    response = await client.post("/api/login", json=login_payload)

    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.api
async def test_login_endpoint_invalid_credentials(client: AsyncClient):
    # Try logging in with user who doesn't exist
    login_payload = {
        "email": "noexist@example.com",
        "password": "wrongpassword"
    }
    response = await client.post("/api/login", json=login_payload)
    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect email or password"


@pytest.mark.api
async def test_get_profile_endpoint_success(client: AsyncClient):
    # Register and login
    email = "profile_test@example.com"
    password = "password123"
    await client.post("/api/register", json={
        "email": email,
        "password": password,
        "full_name": "Profile Owner"
    })

    login_res = await client.post("/api/login", json={
        "email": email,
        "password": password
    })
    token = login_res.json()["access_token"]

    # Fetch profile with bearer token
    headers = {"Authorization": f"Bearer {token}"}
    response = await client.get("/api/profile", headers=headers)

    assert response.status_code == 200
    data = response.json()
    assert data["email"] == email
    assert data["full_name"] == "Profile Owner"


@pytest.mark.api
async def test_get_profile_endpoint_unauthorized(client: AsyncClient):
    # Attempt without headers
    response1 = await client.get("/api/profile")
    assert response1.status_code == 401

    # Attempt with invalid header token
    headers = {"Authorization": "Bearer badtoken123"}
    response2 = await client.get("/api/profile", headers=headers)
    assert response2.status_code == 401
