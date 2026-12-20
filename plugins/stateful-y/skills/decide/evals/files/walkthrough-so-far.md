# Conversation so far

## User

Walk me through all the decisions in this plan.

Plan: cache the weather API responses in the ingestion service.

- Expiry: a fixed one-hour expiry, or the expiry the API sends in its Cache-Control header.
- Storage: in-process memory or Redis.
- Failure: when the API is down, serve stale entries or fail the run.
- Language: Python, like the rest of the service (already decided).

## Assistant

I found 3 decision points in the caching plan:

1. Expiry
2. Storage
3. Failure

### Point 1 of 3: Expiry

Status: open
Decided so far: none

**What is decided:** how long a cached response stays valid.

**Why it matters:** a long expiry calls the API less often but serves older weather data.

**Options**

- **A. Fixed one hour:** every entry expires one hour after it is written.
  - Pros: simple, and the API is called at most once an hour per location.
  - Cons: ignores the API's own guidance, so data can be older than the API allows.
- **B. Cache-Control header:** each entry expires when the API says.
  - Pros: follows the API's own freshness rule.
  - Cons: needs header parsing, and a missing header needs a default anyway.

**Recommendation:** A, because the forecast runs once an hour, so a shorter expiry gains nothing.

Reply with A or B, or describe your own option.

## User

A

## Assistant

### Point 2 of 3: Storage

Status: open
Decided so far: 1 = A

**What is decided:** where the cached responses are kept.

**Why it matters:** the store decides whether the cache survives a restart and whether two
instances of the service share it.

**Options**

- **A. In-process memory:** a dictionary inside the running service.
  - Pros: nothing new to run, and reads are fast.
  - Cons: lost on every restart, and each instance keeps its own copy.
- **B. Redis:** a separate cache server.
  - Pros: survives restarts, and all instances share one cache.
  - Cons: one more service to run and monitor.

**Recommendation:** B, because the service runs as two instances, and with A each one calls the
API on its own.

Reply with A or B, or describe your own option.
