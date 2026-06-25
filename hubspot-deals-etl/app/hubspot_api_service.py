import time
import httpx
from typing import Iterable
from tenacity import retry, stop_after_attempt, wait_exponential_jitter
from app.config import (
    HUBSPOT_API_BASE_URL,
    HUBSPOT_TIMEOUT_SECONDS,
    HUBSPOT_REQUESTS_PER_WINDOW,
    HUBSPOT_WINDOW_SECONDS,
)


class HubSpotAPIService:
    def __init__(self):
        self._client = httpx.Client(timeout=HUBSPOT_TIMEOUT_SECONDS)
        self._window_start = time.time()
        self._requests_in_window = 0

    def _rate_limit(self):
        now = time.time()
        elapsed = now - self._window_start
        if elapsed >= HUBSPOT_WINDOW_SECONDS:
            self._window_start = now
            self._requests_in_window = 0
        if self._requests_in_window >= HUBSPOT_REQUESTS_PER_WINDOW:
            sleep_for = HUBSPOT_WINDOW_SECONDS - elapsed
            if sleep_for > 0:
                time.sleep(sleep_for)
            self._window_start = time.time()
            self._requests_in_window = 0
        self._requests_in_window += 1

    @retry(
        reraise=True,
        stop=stop_after_attempt(4),
        wait=wait_exponential_jitter(initial=1, max=16),
    )
    def _request(self, method: str, url: str, headers: dict, params: dict | None = None):
        self._rate_limit()
        resp = self._client.request(method, url, headers=headers, params=params)
        if resp.status_code in (429, 500, 502, 503, 504):
            raise httpx.HTTPStatusError("Transient error", request=resp.request, response=resp)
        return resp

    def validate_token(self, access_token: str) -> bool:
        headers = {"Authorization": f"Bearer {access_token}"}
        url = f"{HUBSPOT_API_BASE_URL}/crm/v3/objects/deals"
        resp = self._request("GET", url, headers=headers, params={"limit": 1, "archived": False})
        if resp.status_code == 200:
            return True
        return False

    def get_deals(
        self,
        access_token: str,
        properties: list[str],
        limit: int = 100,
        archived: bool = False,
        after: str | None = None,
    ) -> dict:
        headers = {"Authorization": f"Bearer {access_token}"}
        url = f"{HUBSPOT_API_BASE_URL}/crm/v3/objects/deals"
        params = {
            "limit": limit,
            "archived": str(archived).lower(),
            "properties": ",".join(properties),
        }
        if after:
            params["after"] = after
        resp = self._request("GET", url, headers=headers, params=params)
        resp.raise_for_status()
        return resp.json()

