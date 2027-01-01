from decimal import Decimal

def check_rate_alert(rate: Decimal, threshold: Decimal) -> bool:
    """Return True when the rate meets or exceeds the threshold."""
    return rate >= threshold