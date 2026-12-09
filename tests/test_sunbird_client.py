import pytest
import requests

from wummula.config import SunbirdSettings
from wummula.sunbird_client import (SunbirdClient, SunbirdConfigError, SunbirdHTTPError,
                                    SunbirdResponseError, SunbirdTimeout)

S = SunbirdSettings(base_url="https://example.test", chat_path="/tasks/chat/completions", model="sunflower-14b",
                    max_retries=2, backoff_base_seconds=1.0)


class Resp:
    def __init__(self, status, body=None, text="", headers=None):
        self.status_code, self._body, self.text, self.headers = status, body, text, headers or {}

    def json(self):
        if self._body is None:
            raise ValueError("no json")
        return self._body


class Session:
    def __init__(self, items):
        self.items, self.calls = list(items), []

    def post(self, url, json, headers, timeout):
        self.calls.append({"url": url, "json": json, "headers": headers, "timeout": timeout})
        item = self.items.pop(0)
        if isinstance(item, Exception):
            raise item
        return item


OK = Resp(200, {"choices": [{"message": {"content": " Oli otya "}}]})


def client(items, sleeps=None):
    sess = Session(items)
    return SunbirdClient(S, "k", session=sess, sleep=(sleeps.append if sleeps is not None else lambda s: None)), sess


def test_missing_key():
    with pytest.raises(SunbirdConfigError):
        SunbirdClient(S, None)


def test_success_request_shape():
    c, sess = client([OK])
    assert c.chat([{"role": "user", "content": "hi"}]) == "Oli otya"
    call = sess.calls[0]
    assert call["url"] == "https://example.test/tasks/chat/completions"
    assert call["json"]["model"] == "sunflower-14b"
    assert call["headers"]["Authorization"] == "Bearer k"


def test_retries_with_backoff_then_succeeds():
    sleeps = []
    c, sess = client([requests.Timeout(), Resp(503, text="busy"), OK], sleeps)
    assert c.chat([]) == "Oli otya"
    assert sleeps == [1.0, 2.0] and len(sess.calls) == 3


def test_retry_after_header_respected():
    sleeps = []
    c, _ = client([Resp(429, text="slow down", headers={"Retry-After": "3"}), OK], sleeps)
    c.chat([])
    assert sleeps == [3.0]


def test_gives_up_after_retries():
    c, sess = client([requests.Timeout()] * 3)
    with pytest.raises(SunbirdTimeout):
        c.chat([])
    assert len(sess.calls) == 3


def test_non_retryable_error_has_clear_hint():
    c, sess = client([Resp(401, text="bad key")])
    with pytest.raises(SunbirdHTTPError) as e:
        c.chat([])
    assert "SUNBIRD_API_KEY" in str(e.value) and len(sess.calls) == 1


def test_bad_response_format():
    c, _ = client([Resp(200, {"unexpected": True}, text="{}")])
    with pytest.raises(SunbirdResponseError):
        c.chat([])


def test_deadline_stops_attempts():
    c, sess = client([OK])
    with pytest.raises(SunbirdTimeout):
        c.chat([], deadline=0.0)  # already passed
    assert sess.calls == []
