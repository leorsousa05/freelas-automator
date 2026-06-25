import asyncio
import uuid
from contextlib import asynccontextmanager

import bcrypt as bcrypt_lib
from httpx import ASGITransport, AsyncClient

from app.main import app
from app.api.auth import verify_password


@asynccontextmanager
async def make_authed_client(prefix: str):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        email = f"{prefix}_{uuid.uuid4().hex[:8]}@example.com"
        response = await client.post("/api/auth/register", json={"email": email, "password": "pass123"})
        assert response.status_code == 200
        payload = response.json()
        client.headers.update({"Authorization": f"Bearer {payload['access_token']}"})
        yield client, payload["user"]["id"]


def test_register_and_me():
    async def scenario():
        async with make_authed_client("me") as (client, user_id):
            response = await client.get("/api/auth/me")
            assert response.status_code == 200
            data = response.json()
            assert data["id"] == user_id
            assert data["email"].startswith("me_")

    asyncio.run(scenario())


def test_accounts_are_scoped_per_user():
    async def scenario():
        async with make_authed_client("alpha") as (client_a, _), make_authed_client("beta") as (client_b, _):
            shared_username = f"shared_{uuid.uuid4().hex[:8]}"
            resp_a = await client_a.post("/api/accounts", json={"username": shared_username, "password": "pass123"})
            resp_b = await client_b.post("/api/accounts", json={"username": shared_username, "password": "pass123"})
            assert resp_a.status_code == 200
            assert resp_b.status_code == 200

            accounts_a = (await client_a.get("/api/accounts")).json()
            accounts_b = (await client_b.get("/api/accounts")).json()

            assert {item["username"] for item in accounts_a} == {shared_username}
            assert {item["username"] for item in accounts_b} == {shared_username}

    asyncio.run(scenario())


def test_verify_password_accepts_legacy_bcrypt_hash():
    legacy_hash = bcrypt_lib.hashpw(b"pass123", bcrypt_lib.gensalt()).decode()
    assert verify_password("pass123", legacy_hash) is True
