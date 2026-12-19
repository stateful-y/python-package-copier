# Tasks

## 1. Retries

- [ ] 1.1 Mount a `Retry` object on a shared session in `src/weatherfetch/client.py`, and use
  the session in `get_forecast` and `create_alert` (design D1)
- [ ] 1.2 Log the retry count in `src/weatherfetch/client.py`
- [ ] 1.3 Write the new `tests/test_client_retries.py` with a fake server for both scenarios of
  the spec; verify `pytest tests/test_client_retries.py` passes
