from urllib.request import urlopen
from urllib.error import URLError
import json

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