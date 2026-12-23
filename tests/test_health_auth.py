import httpx
import pytest


@pytest.mark.smoke
def test_health(api_client: httpx.Client):
    resp = api_client.get("/api/health")
    assert resp.status_code == 200


def test_me_requires_auth(api_client: httpx.Client):
    resp = api_client.get("/api/me")
    assert resp.status_code == 401


def test_login_locked_user(api_client: httpx.Client):
    resp = api_client.post("/api/login", json={"username": "locked", "password": "Locked123!"})
    assert resp.status_code == 423


def test_user_forbidden_on_admin_create(user_client: httpx.Client):
    resp = user_client.post("/api/products", json={"name": "Tiltott", "price": 1000})
    assert resp.status_code == 403