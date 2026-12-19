# weather-client Specification

## Purpose
Read forecasts from the weather API and create alerts on it, from one client module.

## Requirements

### Requirement: The client reads a forecast

The client SHALL return the forecast of one location as a dictionary.

#### Scenario: A location has a forecast

- **WHEN** the client asks for the forecast of a known location
- **THEN** it returns the API's forecast as a dictionary

### Requirement: The client creates an alert

The client SHALL create one alert on the API for each call.

#### Scenario: An alert is created

- **WHEN** the client is called with a location and a threshold
- **THEN** the API holds one new alert for that location
