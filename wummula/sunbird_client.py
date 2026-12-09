"""Minimal client for Sunbird AI's OpenAI-compatible chat completions endpoint."""
from __future__ import annotations

import time
from typing import Callable

import requests

from .config import SunbirdSettings


class SunbirdError(Exception):
    """Base class for all Sunbird client errors."""


class SunbirdConfigError(SunbirdError):
    pass


class SunbirdTimeout(SunbirdError):
    pass


class SunbirdHTTPError(SunbirdError):
    def __init__(self, status: int, message: str):
        super().__init__(f"HTTP {status}: {message}")
        self.status = status


class SunbirdResponseError(SunbirdError):
    """The API answered 2xx but the body was not in the expected format."""


_RETRYABLE_STATUS = {429, 500, 502, 503, 504}

_HINTS = {
    400: "Bad request. Check the model name in config/settings.yaml (expected 'sunflower-14b').",
    401: "Unauthorised. Check SUNBIRD_API_KEY in your .env (or Vercel environment variables).",
    403: "Forbidden. Check SUNBIRD_API_KEY and that your Sunbird account can use this model.",
    404: "Endpoint not found. Verify sunbird.base_url and sunbird.chat_path in config/settings.yaml.",
    429: "Rate limit exceeded on your Sunbird account.",
}


class SunbirdClient:
    def __init__(
        self,
        settings: SunbirdSettings,
        api_key: str | None,
        session: requests.Session | None = None,
        sleep: Callable[[float], None] = time.sleep,
        clock: Callable[[], float] = time.monotonic,
    ):
        if not api_key:
            raise SunbirdConfigError(
                "SUNBIRD_API_KEY is not set. Copy .env.example to .env and add your key."
            )
        self.settings = settings
        self._api_key = api_key
        self._session = session or requests.Session()
        self._sleep = sleep
        self._clock = clock

    def chat(
        self,
        messages: list[dict[str, str]],
        *,
        temperature: float | None = None,
        max_tokens: int | None = None,
        deadline: float | None = None,
    ) -> str:
        """Send a chat completion request and return the assistant text.

        `deadline` is an absolute time from `clock()`; no attempt starts after it.
        """
        s = self.settings
        payload = {
            "model": s.model,
            "messages": messages,
            "temperature": s.temperature if temperature is None else temperature,
            "max_tokens": s.max_tokens if max_tokens is None else max_tokens,
        }
        headers = {"Authorization": f"Bearer {self._api_key}", "Content-Type": "application/json"}
        last_error: SunbirdError | None = None

        for attempt in range(s.max_retries + 1):
            timeout = s.timeout_seconds
            if deadline is not None:
                remaining = deadline - self._clock()
                if remaining < 1.0:
                    raise last_error or SunbirdTimeout("Request budget exhausted before calling Sunbird.")
                timeout = min(timeout, remaining)
            retry_after: float | None = None
            try:
                resp = self._session.post(s.chat_url, json=payload, headers=headers, timeout=timeout)
            except requests.Timeout:
                last_error = SunbirdTimeout(f"Sunbird did not answer within {timeout:.0f}s.")
            except requests.RequestException as exc:
                last_error = SunbirdError(f"Could not reach Sunbird at {s.chat_url}: {exc}")
            else:
                if resp.status_code == 200:
                    return self._extract_text(resp)
                hint = _HINTS.get(resp.status_code, "")
                last_error = SunbirdHTTPError(resp.status_code, f"{hint} Body: {resp.text[:300]}".strip())
                if resp.status_code not in _RETRYABLE_STATUS:
                    raise last_error
                retry_after = _parse_retry_after(resp.headers.get("Retry-After"))

            if attempt < s.max_retries:
                delay = retry_after if retry_after is not None else s.backoff_base_seconds * (2**attempt)
                delay = min(delay, s.max_backoff_seconds)
                if deadline is not None and self._clock() + delay >= deadline - 1.0:
                    break
                self._sleep(delay)

        assert last_error is not None
        raise last_error

    @staticmethod
    def _extract_text(resp: requests.Response) -> str:
        try:
            data = resp.json()
            content = data["choices"][0]["message"]["content"]
        except (ValueError, KeyError, IndexError, TypeError) as exc:
            raise SunbirdResponseError(f"Unexpected response format: {resp.text[:300]}") from exc
        if not isinstance(content, str) or not content.strip():
            raise SunbirdResponseError("Sunbird returned an empty reply.")
        return content.strip()


def _parse_retry_after(value: str | None) -> float | None:
    if not value:
        return None
    try:
        return max(0.0, float(value))
    except ValueError:
        return None
