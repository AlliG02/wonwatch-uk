from urllib.request import urlopen
from urllib.error import URLError
import json

def fetch_history(url: str) -> list[dict]:
    """Fetch historical exchange rates and validate the response structure."""
    try:
        with urlopen(url, timeout=30) as response:
            data = json.loads(response.read().decode("utf-8"))
    except TimeoutError:
        print("Historical request timed out")
        raise
    except URLError as e:
        print(f"Historical request failed: {e}")
        raise

    if not isinstance(data, list) or not data:
        raise ValueError("Historical response must be a non-empty list")

    if not all(isinstance(record, dict) for record in data):
        raise ValueError("Every historical record must be a dictionary")

    return data

def fetch_rate(url: str) -> dict:
    """Fetch an exchange-rate response and return its decoded JSON."""
    try:
        with urlopen(url, timeout=10) as response:
            raw_bytes = response.read()
            text = raw_bytes.decode("utf-8")
            data = json.loads(text)
            return data
    except TimeoutError:
        print("Request timed out")
        raise
    except URLError as e:
        print(f"Request failed: {e}")
        raise