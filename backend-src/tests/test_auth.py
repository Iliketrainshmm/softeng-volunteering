from http import HTTPStatus

from httpx import AsyncClient


def _unique_user() -> dict[str, str]:
    return {"username": "test_user", "password": "Password123!"}


async def test_register(client: AsyncClient):
    user = _unique_user()
    response = await client.post("/api/auth/register", json=user)
    assert response.status_code == HTTPStatus.CREATED
    data = response.json()

    assert data["username"] == user["username"]
    assert "uuid" in data
    assert "password" not in data


async def test_register_duplicate(client: AsyncClient):
    user = _unique_user()
    await client.post("/api/auth/register", json=user)
    response = await client.post("/api/auth/register", json=user)

    assert response.status_code == HTTPStatus.CONFLICT


async def test_login(client: AsyncClient):
    user = _unique_user()
    await client.post("/api/auth/register", json=user)
    response = await client.post("/api/auth/login", json=user)
    assert response.status_code == HTTPStatus.OK
    data = response.json()

    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert data["user"]["username"] == user["username"]


async def test_login_wrong_password(client: AsyncClient):
    user = _unique_user()
    await client.post("/api/auth/register", json=user)
    response = await client.post(
        "/api/auth/login", json={"username": user["username"], "password": "wrong"}
    )

    assert response.status_code == HTTPStatus.UNAUTHORIZED


async def test_login_nonexistent_user(client: AsyncClient):
    response = await client.post(
        "/api/auth/login", json={"username": "doesnotexist", "password": "pass"}
    )

    assert response.status_code == HTTPStatus.UNAUTHORIZED


async def test_me(client: AsyncClient):
    user = _unique_user()
    await client.post("/api/auth/register", json=user)
    login_response = await client.post("/api/auth/login", json=user)
    token = login_response.json()["access_token"]

    response = await client.get(
        "/api/auth/me", headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    data = response.json()
    assert data["username"] == user["username"]
    assert "password" not in data


async def test_me_no_token(client: AsyncClient):
    response = await client.get("/api/auth/me")
    assert response.status_code == HTTPStatus.UNAUTHORIZED


async def test_me_invalid_token(client: AsyncClient):
    response = await client.get(
        "/api/auth/me", headers={"Authorization": "Bearer invalid.token.here"}
    )
    assert response.status_code == HTTPStatus.UNAUTHORIZED
