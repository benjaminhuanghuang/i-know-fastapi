from httpx import AsyncClient


async def test_register_login_refresh_flow(client: AsyncClient) -> None:
    register_response = await client.post(
        "/api/v1/auth/register",
        json={"email": "ada@example.com", "password": "lovelace123", "full_name": "Ada Lovelace"},
    )
    assert register_response.status_code == 201
    assert register_response.json()["email"] == "ada@example.com"

    duplicate_response = await client.post(
        "/api/v1/auth/register",
        json={"email": "ada@example.com", "password": "lovelace123", "full_name": "Ada Lovelace"},
    )
    assert duplicate_response.status_code == 409

    login_response = await client.post(
        "/api/v1/auth/login", json={"email": "ada@example.com", "password": "lovelace123"}
    )
    assert login_response.status_code == 200
    tokens = login_response.json()
    assert tokens["access_token"]

    refresh_response = await client.post(
        "/api/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]}
    )
    assert refresh_response.status_code == 200


async def test_login_rejects_wrong_password(client: AsyncClient) -> None:
    await client.post(
        "/api/v1/auth/register",
        json={"email": "grace@example.com", "password": "hoppercode1", "full_name": "Grace Hopper"},
    )

    response = await client.post(
        "/api/v1/auth/login", json={"email": "grace@example.com", "password": "wrong"}
    )
    assert response.status_code == 401
