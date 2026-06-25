import asyncio
import uuid
from unittest.mock import patch

from httpx import ASGITransport, AsyncClient
from sqlalchemy.exc import IntegrityError

from app.database import SessionLocal, get_db
from app.main import app


async def _auth_client():
    transport = ASGITransport(app=app)
    client = AsyncClient(transport=transport, base_url="http://test")
    email = f"test_{uuid.uuid4().hex[:8]}@example.com"
    resp = await client.post("/api/auth/register", json={"email": email, "password": "pass123"})
    assert resp.status_code == 200
    token = resp.json()["access_token"]
    client.headers.update({"Authorization": f"Bearer {token}"})
    return client


class CommitFailingSession:
    def __init__(self, db):
        self._db = db

    def __getattr__(self, name):
        return getattr(self._db, name)

    def commit(self):
        raise IntegrityError("INSERT INTO accounts", {}, Exception("duplicate key"))


def test_create_and_list_accounts():
    async def scenario():
        client = await _auth_client()
        try:
            username = f"testuser_{uuid.uuid4().hex[:8]}"
            response = await client.post("/api/accounts", json={"username": username, "password": "pass123"})
            assert response.status_code == 200
            data = response.json()
            assert data["username"] == username
            assert "password" not in data

            response = await client.get("/api/accounts")
            assert response.status_code == 200
            assert len(response.json()) >= 1
        finally:
            await client.aclose()

    asyncio.run(scenario())


def test_create_duplicate_account_for_same_user_returns_400():
    async def scenario():
        client = await _auth_client()
        try:
            username = f"dup_{uuid.uuid4().hex[:8]}"
            first = await client.post("/api/accounts", json={"username": username, "password": "pass123"})
            assert first.status_code == 200

            second = await client.post("/api/accounts", json={"username": username, "password": "pass123"})
            assert second.status_code == 400
            assert second.json()["detail"] == "Conta já existe para este usuário e plataforma"
        finally:
            await client.aclose()

    asyncio.run(scenario())


def test_create_account_integrity_error_is_translated_to_400():
    async def scenario():
        client = await _auth_client()
        original_override = app.dependency_overrides.get(get_db)

        async def override_get_db():
            db = SessionLocal()
            try:
                yield CommitFailingSession(db)
            finally:
                db.close()

        app.dependency_overrides[get_db] = override_get_db
        try:
            response = await client.post("/api/accounts", json={"username": f"err_{uuid.uuid4().hex[:8]}", "password": "pass123"})
            assert response.status_code == 400
            assert response.json()["detail"] == "Conta já existe para este usuário e plataforma"
        finally:
            if original_override is None:
                app.dependency_overrides.pop(get_db, None)
            else:
                app.dependency_overrides[get_db] = original_override
            await client.aclose()

    asyncio.run(scenario())


def test_get_login_status_for_existing_account():
    async def scenario():
        client = await _auth_client()
        try:
            username = f"testuser_{uuid.uuid4().hex[:8]}"
            create_resp = await client.post("/api/accounts", json={"username": username, "password": "pass123"})
            assert create_resp.status_code == 200
            account_id = create_resp.json()["id"]

            response = await client.get(f"/api/accounts/{account_id}/login-status")
            assert response.status_code == 200
            assert response.json()["is_logging_in"] is False
        finally:
            await client.aclose()

    asyncio.run(scenario())


def test_get_login_status_for_missing_account_returns_404():
    async def scenario():
        client = await _auth_client()
        try:
            response = await client.get(f"/api/accounts/{uuid.uuid4()}/login-status")
            assert response.status_code == 404
        finally:
            await client.aclose()

    asyncio.run(scenario())


def test_test_credentials_for_existing_account():
    async def scenario():
        client = await _auth_client()
        try:
            username = f"testuser_{uuid.uuid4().hex[:8]}"
            create_resp = await client.post("/api/accounts", json={"username": username, "password": "pass123"})
            assert create_resp.status_code == 200
            account_id = create_resp.json()["id"]

            with patch("app.api.accounts.test_credentials", return_value={"success": True, "message": "Login válido."}):
                response = await client.post(f"/api/accounts/{account_id}/test-credentials")
                assert response.status_code == 200
                assert response.json()["success"] is True
        finally:
            await client.aclose()

    asyncio.run(scenario())


def test_test_credentials_for_missing_account_returns_404():
    async def scenario():
        client = await _auth_client()
        try:
            with patch("app.api.accounts.test_credentials", return_value={"success": True, "message": "Login válido."}):
                response = await client.post(f"/api/accounts/{uuid.uuid4()}/test-credentials")
                assert response.status_code == 404
        finally:
            await client.aclose()

    asyncio.run(scenario())


def test_update_account_conflict_returns_400():
    async def scenario():
        client = await _auth_client()
        try:
            first = await client.post("/api/accounts", json={"username": f"u_{uuid.uuid4().hex[:8]}", "password": "pass123"})
            second = await client.post("/api/accounts", json={"username": f"v_{uuid.uuid4().hex[:8]}", "password": "pass123"})
            assert first.status_code == 200
            assert second.status_code == 200

            response = await client.put(
                f"/api/accounts/{first.json()['id']}",
                json={"username": second.json()["username"]},
            )
            assert response.status_code == 400
            assert response.json()["detail"] == "Conta já existe para este usuário e plataforma"
        finally:
            await client.aclose()

    asyncio.run(scenario())
