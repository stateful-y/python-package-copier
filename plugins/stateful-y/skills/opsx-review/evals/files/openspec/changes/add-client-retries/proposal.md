# Proposal

## Why

The weather API fails about one request in fifty with a 503 error. Each failure stops the
nightly ingestion run.

## What Changes

- Every request of the client is retried up to three times after a 5xx error, with a wait of
  1, 2 and 4 seconds.
- The retry count is logged.

## Capabilities

### New Capabilities

(none)

### Modified Capabilities

- `weather-client`: requests are retried after a server error.

## Impact

- `src/weatherfetch/client.py`
- New: `tests/test_client_retries.py`
