from __future__ import annotations

from urllib.parse import quote

import httpx


class ApiError(Exception):
    pass


class ApiClient:
    def __init__(self, base_url: str, timeout: float = 5.0):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def _request(self, method: str, path: str, **kwargs):
        url = self.base_url + path
        try:
            response = httpx.request(method, url, timeout=self.timeout, **kwargs)
        except httpx.ConnectError:
            raise ApiError(f"Сервер {self.base_url} недоступен. Запустите сервис командой из README.") from None
        except httpx.TimeoutException:
            raise ApiError(f"Сервер {self.base_url} не ответил за {self.timeout:.0f} с.") from None
        try:
            body = response.json()
        except ValueError:
            body = {}
        if response.status_code >= 400:
            detail = body.get("detail", "сервер не сообщил подробности")
            if isinstance(detail, list):
                fields = [str(x.get("loc", ["?"])[-1]) for x in detail]
                detail = "неверные поля: " + ", ".join(fields)
            raise ApiError(f"Ошибка {response.status_code}: {detail}")
        return body

    def health(self):
        return self._request("GET", "/health")

    def group_stats(self, name: str):
        return self._request("GET", f"/groups/{quote(name, safe='')}/stats")

    def top_features(self, limit: int = 5):
        return self._request("GET", "/features/top", params={"limit": limit})

    def predict(self, data: dict):
        return self._request("POST", "/predict", json=data)
