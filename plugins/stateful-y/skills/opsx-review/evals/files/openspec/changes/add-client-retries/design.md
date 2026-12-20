# Design

## Context

`src/weatherfetch/client.py` has two calls: `get_forecast` (GET) and `create_alert` (POST).
Each call of `create_alert` creates a new alert on the API.

## Decisions

### D1. One retry wrapper for every request

A `urllib3` `Retry` object is mounted on one `requests.Session`, with `total=3`,
`backoff_factor=1` and `status_forcelist=[500, 502, 503, 504]`. `allowed_methods` is set to
`None`, so every method is retried, POST included. Both calls use this session.

- Alternative: a retry loop in each function. Rejected, because the wrapper is one place.

## Risks / Trade-offs

- A run takes up to seven seconds longer when the API fails three times in a row.
