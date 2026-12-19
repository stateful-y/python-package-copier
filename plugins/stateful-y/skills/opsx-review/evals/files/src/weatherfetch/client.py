"""A small client for the weather API."""

import requests

BASE_URL = "https://api.example.com"


def get_forecast(location: str) -> dict:
    """Return the forecast for one location."""
    response = requests.get(f"{BASE_URL}/forecast/{location}", timeout=10)
    response.raise_for_status()
    return response.json()


def create_alert(location: str, threshold: float) -> dict:
    """Create a price alert for one location. Each call creates a new alert."""
    response = requests.post(f"{BASE_URL}/alerts", json={"location": location, "threshold": threshold}, timeout=10)
    response.raise_for_status()
    return response.json()
