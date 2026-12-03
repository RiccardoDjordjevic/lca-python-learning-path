# Lesson 7: Calling a web API

> **Design lesson: never trust the network.**
> Networks are slow, servers go down, and responses change shape. Robust code expects all of it.

## 🌱 The LCA idea: electricity isn't always equally dirty

So far the use phase would use one **annual average** grid factor (177 gCO2/kWh for the UK in 2025). But the real carbon intensity of the grid changes **every half hour**, depending on how much wind, sun, gas and nuclear is running. Charging a laptop on a windy night can be several times cleaner than on a still winter evening.

The **[Carbon Intensity API](https://carbonintensity.org.uk/)** from Great Britain's National Energy System Operator publishes this live, for free, with no API key:

```bash
curl https://api.carbonintensity.org.uk/intensity
```

```json
{"data": [{"from": "2026-12-03T21:00Z", "to": "2026-12-03T21:30Z",
           "intensity": {"forecast": 235, "actual": 244, "index": "very high"}}]}
```

Docs: <https://carbon-intensity.github.io/api-definitions/>

## 🧱 The coding ideas: the 5 rules of calling an API

| # | Rule | In the code |
|---|---|---|
| 1 | **Always set a timeout.** Without one, your program can hang forever. | `session.get(url, timeout=5)` |
| 2 | **Check the status code.** `200` = OK, `4xx` = *your* request is wrong, `5xx` = *their* server has a problem. | `if response.status_code == 200: ...` |
| 3 | **Never trust the response shape.** Fields can be missing or `null`. | `parse_intensity()` checks everything |
| 4 | **Retry only what can recover by itself** (timeouts, 5xx), with growing waits. Never retry a 4xx. | exponential backoff: 1 s, 2 s, 4 s… |
| 5 | **Wrap library errors in your own type**, so callers don't need to know about `requests`. | `CarbonIntensityError` |

Plus one design principle: **graceful degradation**. If the API is down, fall back to the annual average and *say so*, rather than crashing.

### Dependency injection: testing without the internet

Tests that call real APIs are slow, flaky, and fail on a train. So `get_json` takes the HTTP `session` and the `sleep` function **as parameters**:

```python
def get_json(path, session=None, timeout=5.0, retries=2, backoff_s=1.0, sleep=None): ...
```

Real code passes nothing and gets the real ones. Tests pass **fakes** that replay prepared responses instantly (see `FakeSession` in `test_carbon_intensity.py`). This is **dependency injection**, and it's one of the most useful ideas in software design.

### Split parsing from fetching

`parse_intensity(payload)` is a **pure function**: dict in, number out, no network. You can test every weird response shape without a server. (It's lesson 4's separation again, applied to the network.)

## 🛠️ What to do

In `carbon_intensity.py`:

1. **`parse_intensity(payload)`**: return `actual`, or `forecast` if `actual` is `None`. Raise `CarbonIntensityError` for any missing key, wrong type or negative value.
2. **`get_json(...)`**: implement the retry loop. For each attempt:
   - call `session.get(url, timeout=timeout, ...)`
   - on `requests.Timeout` / `requests.ConnectionError` → retryable
   - on status `200` → `return response.json()` (non-JSON body → `CarbonIntensityError`)
   - on status `4xx` → raise `RequestRejectedError` **immediately**
   - on status `5xx` → retryable
   - if retryable and attempts remain: `sleep(backoff_s * 2 ** (attempt - 1))` and loop again
3. **`grid_factor_kg_per_kwh(fallback)`**: try the API, convert grams → kg, return `(value, "live ...")`. On `CarbonIntensityError`, log a warning and return `(fallback, "annual average ...")`.

Then try the CLI:

```bash
cd lessons/07_api_handling
pytest -v                                  # offline: uses fakes
python grid.py --kwh 40                    # 40 kWh: one year of laptop use
python grid.py --kwh 40 --postcode RG10    # regional (outward postcode only)
python grid.py --kwh 40 --postcode ZZZZ    # a 4xx error, handled
python grid.py --kwh 40 -v                 # see the debug logs

LCA_NETWORK_TESTS=1 pytest -v -k real_api  # one opt-in test against the real API (macOS/Linux)
```

**Simulate an outage:** turn off your Wi-Fi and run `python grid.py --kwh 40`. You should see a warning and the annual-average fallback, not a crash.

## ✅ Checklist

- [ ] All tests pass, with no network needed.
- [ ] Every `session.get` call has a `timeout`.
- [ ] A 4xx error is never retried; timeouts and 5xx are.
- [ ] With Wi-Fi off, `grid.py` still prints a result.

## 🤔 Think about it

1. Why is retrying a `400 Bad Request` pointless, but retrying a `503 Service Unavailable` sensible?
2. Why does the wait *double* each time instead of staying at 1 second? Think about 10,000 clients all retrying a struggling server at once.
3. For an LCA covering a laptop's **whole 4-year life**, is the live "right now" value actually better than the annual average? When *would* a live or hourly factor be the right choice? (Think: scheduling when to charge an electric car.)

## 💡 Stretch

- Add a simple **cache**: save the last successful response to a JSON file with a timestamp, and reuse it if it's less than 30 minutes old.
- Use the `/intensity/date/{YYYY-MM-DD}` endpoint to compute the **average** intensity over a whole day.
- Read the `generationmix` field from the regional endpoint and print the share of wind and solar.

➡️ Next: **[Lesson 8: Capstone](../08_capstone_lca_tool/README.md)**
