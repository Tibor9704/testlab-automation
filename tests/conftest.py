from collections.abc import Iterator
import os
import time
import httpx
import pytest
from pathlib import Path
from playwright.sync_api import Page, sync_playwright

BASE_URL = os.getenv("TESTLAB_URL", "https://testlab-4ilj.onrender.com").rstrip("/")
ARTIFACT_DIR = Path("reports/artifacts")


def _wait_for_api(client: httpx.Client, timeout_seconds: float = 90.0) -> None:
    deadline = time.monotonic() + timeout_seconds
    last_err: Exception | None = None
    while time.monotonic() < deadline:
        try:
            resp = client.get("/api/health", timeout=10.0)
            if resp.status_code == 200:
                return
        except Exception as exc:
            last_err = exc
        time.sleep(2.0)
    raise RuntimeError(f"API nem vált elérhetővé {timeout_seconds}s alatt: {last_err}")


@pytest.fixture(scope="session")
def api_client() -> Iterator[httpx.Client]:
    with httpx.Client(base_url=BASE_URL, timeout=15.0) as client:
        _wait_for_api(client)
        yield client


def _login(client: httpx.Client, username: str, password: str) -> str:
    resp = client.post("/api/login", json={"username": username, "password": password})
    resp.raise_for_status()
    data = resp.json()
    token = data.get("token") or data.get("access_token")
    assert token, f"Hiányzó token a válaszban: {data}"
    return token


@pytest.fixture(scope="session")
def admin_client(api_client: httpx.Client) -> Iterator[httpx.Client]:
    token = _login(api_client, "admin", "Admin123!")
    with httpx.Client(
        base_url=BASE_URL,
        timeout=15.0,
        headers={"Authorization": f"Bearer {token}"},
    ) as client:
        yield client


@pytest.fixture(scope="session")
def user_client(api_client: httpx.Client) -> Iterator[httpx.Client]:
    token = _login(api_client, "user", "User123!")
    with httpx.Client(
        base_url=BASE_URL,
        timeout=15.0,
        headers={"Authorization": f"Bearer {token}"},
    ) as client:
        yield client


@pytest.fixture
def reset_state(api_client: httpx.Client) -> Iterator[None]:
    resp = api_client.post("/api/reset")
    assert resp.status_code in (200, 204), f"Reset hiba: {resp.status_code} {resp.text}"
    yield

@pytest.fixture
def shop_page(api_client: httpx.Client, request: pytest.FixtureRequest) -> Iterator[Page]:
    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        context.tracing.start(screenshots=True, snapshots=True, sources=True)
        page = context.new_page()
        page.set_default_timeout(15_000)

        page.goto(f"{BASE_URL}/", wait_until="domcontentloaded")
        page.locator("#rows tr").first.wait_for(state="visible")
        yield page

        failed = request.node.rep_call.failed if hasattr(request.node, "rep_call") else False
        slug = request.node.name
        if failed:
            page.screenshot(path=str(ARTIFACT_DIR / f"{slug}.png"), full_page=True)
            context.tracing.stop(path=str(ARTIFACT_DIR / f"{slug}.zip"))
        else:
            context.tracing.stop()
        context.close()
        browser.close()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)