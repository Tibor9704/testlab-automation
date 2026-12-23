import httpx
import pytest


def test_list_and_sort_products(api_client: httpx.Client):
    resp = api_client.get("/api/products", params={"sort": "price", "limit": 10})
    assert resp.status_code == 200
    payload = resp.json()
    items = payload["items"] if isinstance(payload, dict) and "items" in payload else payload
    assert isinstance(items, list)


@pytest.mark.serial
def test_admin_crud_and_reset(
    api_client: httpx.Client,
    admin_client: httpx.Client,
    reset_state,
):
    created = admin_client.post(
        "/api/products",
        json={"name": "Parfüm", "category": "hardware", "price": 19990},
    )
    assert created.status_code in (200, 201), created.text
    product_id = created.json()["id"]

    fetched = api_client.get(f"/api/products/{product_id}")
    assert fetched.status_code == 200

    deleted = admin_client.delete(f"/api/products/{product_id}")
    assert deleted.status_code in (200, 204)

    missing = api_client.get(f"/api/products/{product_id}")
    assert missing.status_code == 404

def test_admin_create_product_rejects_invalid_category(admin_client: httpx.Client):
    resp = admin_client.post(
        "/api/products",
        json={"name": "Hibás Kategória", "category": "illat", "price": 19990},
    )
    assert resp.status_code == 422
    body = resp.json()
    assert "category" in str(body)