# Spec Delta

## ADDED Requirements

### Requirement: The client retries a failed request

The client SHALL retry a request up to three times after a 5xx response, with waits of 1, 2 and
4 seconds, and SHALL log the number of retries.

#### Scenario: The API fails once

- **WHEN** the API answers a request with 503 once, then with 200
- **THEN** the client returns the second answer and logs one retry

#### Scenario: The API keeps failing

- **WHEN** the API answers four requests in a row with 503
- **THEN** the client raises the last error and logs three retries
