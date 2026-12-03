"""Tests for lesson 7. They never touch the internet: we use FAKE sessions.

Tests that need the network are slow, flaky and fail on a train. So we test
our logic against recorded/fake responses, and keep ONE optional live test.

    pytest -v                                   # offline tests only
    LCA_NETWORK_TESTS=1 pytest -v               # also hit the real API (macOS/Linux)
"""

import os

import pytest
import requests

import carbon_intensity as ci

SAMPLE = {
    "data": [
        {
            "from": "2026-01-01T12:00Z",
            "to": "2026-01-01T12:30Z",
            "intensity": {"forecast": 200, "actual": 180, "index": "moderate"},
        }
    ]
}


class FakeResponse:
    def __init__(self, status_code=200, payload=None, text=""):
        self.status_code = status_code
        self._payload = payload
        self.text = text

    def json(self):
        if self._payload is None:
            raise ValueError("not JSON")
        return self._payload


class FakeSession:
    """Plays back a list of prepared responses (or exceptions), one per .get() call."""

    def __init__(self, *responses):
        self.responses = list(responses)
        self.calls = []

    def get(self, url, timeout=None, headers=None):
        self.calls.append({"url": url, "timeout": timeout})
        item = self.responses.pop(0)
        if isinstance(item, Exception):
            raise item
        return item


def no_sleep(_seconds):
    pass


# --- parsing ------------------------------------------------------------------

def test_parse_prefers_actual():
    assert ci.parse_intensity(SAMPLE) == 180


def test_parse_falls_back_to_forecast_when_actual_is_null():
    payload = {"data": [{"intensity": {"forecast": 200, "actual": None}}]}
    assert ci.parse_intensity(payload) == 200


@pytest.mark.parametrize("bad", [{}, {"data": []}, {"data": [{}]}, None, "oops",
                                 {"data": [{"intensity": {"forecast": None, "actual": None}}]}])
def test_parse_rejects_weird_shapes(bad):
    with pytest.raises(ci.CarbonIntensityError):
        ci.parse_intensity(bad)


def test_parse_regional():
    payload = {"data": [{"shortname": "South England",
                         "data": [{"intensity": {"forecast": 287, "index": "high"}}]}]}
    assert ci.parse_regional_intensity(payload) == ("South England", 287)


# --- the HTTP call --------------------------------------------------------------

def test_fetch_uses_a_timeout():
    session = FakeSession(FakeResponse(200, SAMPLE))
    assert ci.fetch_intensity(session=session) == 180
    assert session.calls[0]["timeout"] is not None


def test_retries_after_a_timeout_then_succeeds():
    session = FakeSession(requests.Timeout("slow"), FakeResponse(200, SAMPLE))
    assert ci.fetch_intensity(session=session, sleep=no_sleep) == 180
    assert len(session.calls) == 2


def test_retries_after_server_error():
    session = FakeSession(FakeResponse(503), FakeResponse(200, SAMPLE))
    assert ci.fetch_intensity(session=session, sleep=no_sleep) == 180


def test_does_not_retry_a_client_error():
    rejected = FakeResponse(400, {"error": {"code": "400", "message": "No postcode match"}})
    session = FakeSession(rejected, FakeResponse(200, SAMPLE))
    with pytest.raises(ci.RequestRejectedError, match="400.*No postcode match"):
        ci.fetch_intensity(session=session, sleep=no_sleep)
    assert len(session.calls) == 1


def test_gives_up_after_all_retries():
    session = FakeSession(*[requests.ConnectionError("offline")] * 3)
    with pytest.raises(ci.CarbonIntensityError, match="Could not reach"):
        ci.fetch_intensity(session=session, retries=2, sleep=no_sleep)
    assert len(session.calls) == 3


def test_backoff_doubles_each_time():
    waits = []
    session = FakeSession(*[requests.Timeout()] * 3, FakeResponse(200, SAMPLE))
    ci.fetch_intensity(session=session, retries=3, backoff_s=1, sleep=waits.append)
    assert waits == [1, 2, 4]


def test_non_json_body_is_an_error():
    session = FakeSession(FakeResponse(200, payload=None))
    with pytest.raises(ci.CarbonIntensityError, match="JSON"):
        ci.fetch_intensity(session=session)


# --- graceful degradation -------------------------------------------------------

def test_live_factor_is_converted_to_kg():
    factor, source = ci.grid_factor_kg_per_kwh(0.177, session=FakeSession(FakeResponse(200, SAMPLE)))
    assert factor == pytest.approx(0.180)
    assert source.startswith("live")


def test_falls_back_to_annual_average_when_api_is_down():
    session = FakeSession(*[requests.ConnectionError()] * 3)
    factor, source = ci.grid_factor_kg_per_kwh(0.177, session=session, sleep=no_sleep)
    assert factor == 0.177
    assert "annual average" in source


# --- one real call, opt-in -------------------------------------------------------

@pytest.mark.skipif(not os.environ.get("LCA_NETWORK_TESTS"), reason="set LCA_NETWORK_TESTS=1")
def test_real_api():
    value = ci.fetch_intensity()
    assert 0 < value < 1000
