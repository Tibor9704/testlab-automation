import httpx
import pytest
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_fixed


def test_teapot_status(api_client: httpx.Client):
    resp = api_client.get("/api/status/418")
    assert resp.status_code == 418


def test_slow_endpoint_timeout(api_client: httpx.Client):
    with pytest.raises(httpx.TimeoutException):
        api_client.get("/api/slow", params={"ms": 3000}, timeout=0.5)


@pytest.mark.serial
def test_flaky_endpoint_with_retry(api_client: httpx.Client, reset_state):
    @retry(
        stop=stop_after_attempt(4),
        wait=wait_fixed(0.1),
        retry=retry_if_exception_type(AssertionError),
        reraise=True,
    )
    def _call():
        resp = api_client.get("/api/flaky")
        assert resp.status_code == 200, f"Flaky hiba: {resp.status_code}"
        return resp

    resp = _call()
    assert resp.status_code == 200