"""Lesson 7 - carbon_intensity.py: a small, robust client for a real web API.

API: UK National Grid ESO "Carbon Intensity API". Free, no key needed.
Docs: https://carbon-intensity.github.io/api-definitions/

    GET https://api.carbonintensity.org.uk/intensity
    -> {"data": [{"from": "...", "to": "...",
                  "intensity": {"forecast": 235, "actual": 244, "index": "high"}}]}

Units: grams of CO2 per kWh (gCO2/kWh). Our factor CSVs use kg, so: / 1000.

The 5 rules of calling an API, all shown below:
    1. Always set a timeout: never wait forever.
    2. Check the HTTP status code: 200 OK isn't guaranteed.
    3. Never trust the response shape: parse it defensively.
    4. Retry only failures that can go away by themselves (timeouts, 5xx), and wait between tries.
    5. Wrap library errors in YOUR error type, so callers don't need to know about `requests`.
"""

from __future__ import annotations

import logging
import time
from typing import Callable

import requests

log = logging.getLogger(__name__)

BASE_URL = "https://api.carbonintensity.org.uk"
DEFAULT_TIMEOUT_S = 5.0


class CarbonIntensityError(Exception):
    """Anything that went wrong while getting a carbon intensity value."""


class RequestRejectedError(CarbonIntensityError):
    """The server said our request is invalid (HTTP 4xx). Retrying won't help."""


# --- 1. Pure parsing: no network, trivial to test ---------------------------

def parse_intensity(payload: object) -> float:
    """Extract gCO2/kWh from a /intensity response.

    Prefer the measured 'actual' value; fall back to 'forecast' when 'actual'
    is null (it is null for the current half hour until it has been measured).
    """
    try:
        intensity = payload["data"][0]["intensity"]  # type: ignore[index]
    except (KeyError, IndexError, TypeError) as error:
        raise CarbonIntensityError(f"Unexpected response shape: {payload!r:.200}") from error

    value = intensity.get("actual")
    if value is None:
        value = intensity.get("forecast")
    if not isinstance(value, (int, float)) or value < 0:
        raise CarbonIntensityError(f"No usable intensity value in {intensity!r}")
    return float(value)


def parse_regional_intensity(payload: object) -> tuple[str, float]:
    """Extract (region name, gCO2/kWh forecast) from a /regional/postcode/<pc> response."""
    try:
        region = payload["data"][0]  # type: ignore[index]
        name = region["shortname"]
        value = region["data"][0]["intensity"]["forecast"]
    except (KeyError, IndexError, TypeError) as error:
        raise CarbonIntensityError(f"Unexpected response shape: {payload!r:.200}") from error
    if not isinstance(value, (int, float)) or value < 0:
        raise CarbonIntensityError(f"No usable intensity value for {name}")
    return name, float(value)


# --- 2. The network call -----------------------------------------------------

def error_message(response) -> str:
    """Best-effort human message from an error response: {"error": {"message": "..."}}."""
    try:
        return str(response.json()["error"]["message"])
    except (ValueError, KeyError, TypeError):
        return response.text.strip()[:200] or "no details"


def get_json(
    path: str,
    session: requests.Session | None = None,
    timeout: float = DEFAULT_TIMEOUT_S,
    retries: int = 2,
    backoff_s: float = 1.0,
    sleep: Callable[[float], None] | None = None,
) -> object:
    """GET BASE_URL + path and return the decoded JSON.

    `session` and `sleep` are parameters so tests can pass fakes in: this is
    called DEPENDENCY INJECTION. The real ones are used when you pass nothing.

    (Why `sleep=None` and not `sleep=time.sleep`? Default values are evaluated
    ONCE, when the function is defined. `None` + the line below looks up
    time.sleep at call time, so tests can still monkeypatch it.)
    """
    session = session or requests.Session()
    sleep = sleep or time.sleep
    url = BASE_URL + path
    attempts = retries + 1

    for attempt in range(1, attempts + 1):
        log.debug("GET %s (attempt %d/%d)", url, attempt, attempts)
        try:
            response = session.get(url, timeout=timeout, headers={"Accept": "application/json"})
        except (requests.Timeout, requests.ConnectionError) as error:
            problem = f"Could not reach {url}: {error}"          # network: worth retrying
        else:
            if response.status_code == 200:
                try:
                    return response.json()
                except ValueError as error:
                    raise CarbonIntensityError(f"{url} did not return JSON") from error
            if 400 <= response.status_code < 500:
                # 4xx = OUR request is wrong. Sending it again won't help: fail now.
                raise RequestRejectedError(
                    f"Request rejected ({response.status_code}) by {url}: {error_message(response)}"
                )
            problem = f"Server error {response.status_code} from {url}"  # 5xx: worth retrying

        if attempt == attempts:
            raise CarbonIntensityError(f"{problem} (gave up after {attempts} attempts)")
        wait = backoff_s * 2 ** (attempt - 1)  # 1s, 2s, 4s... "exponential backoff"
        log.warning("Attempt %d failed (%s). Retrying in %.0fs", attempt, problem, wait)
        sleep(wait)

    raise AssertionError("unreachable")  # the loop always returns or raises


def fetch_intensity(session: requests.Session | None = None, **kwargs) -> float:
    """Current national intensity in gCO2/kWh."""
    return parse_intensity(get_json("/intensity", session=session, **kwargs))


def fetch_regional_intensity(
    postcode: str, session: requests.Session | None = None, **kwargs
) -> tuple[str, float]:
    """Current forecast for the region of an outward postcode such as 'RG10' or 'SW1'."""
    outward = postcode.strip().upper().split()[0]
    payload = get_json(f"/regional/postcode/{outward}", session=session, **kwargs)
    return parse_regional_intensity(payload)


# --- 3. Graceful degradation ---------------------------------------------------

def grid_factor_kg_per_kwh(
    fallback_kg_per_kwh: float, session: requests.Session | None = None, **kwargs
) -> tuple[float, str]:
    """Return (kg CO2e per kWh, where the number came from).

    If the API fails, the program keeps working with the published annual
    average instead of crashing. A tool that is "worse but working" is usually
    better than one that is "perfect or dead". But TELL the user (the 'source' string)!
    """
    try:
        grams = fetch_intensity(session=session, **kwargs)
        return grams / 1000, "live (UK Carbon Intensity API)"
    except CarbonIntensityError as error:
        log.warning("Live grid data unavailable (%s); using annual average", error)
        return fallback_kg_per_kwh, "annual average (DESNZ 2025)"
