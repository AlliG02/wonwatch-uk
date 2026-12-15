import extract
from datetime import date
from decimal import Decimal, InvalidOperation

def clean_date(raw_date: str | None) -> date:
    """date must be a valid ISO date"""
    if not isinstance(raw_date, str):
        raise ValueError("Date must be a string")
    
    try:
        return date.fromisoformat(raw_date.strip())
    except (ValueError) as e:
        raise ValueError("date must be a valid ISO date") from e

def check_base(base: str | None) -> str:

    if not isinstance(base, str):
        raise ValueError("base must be a string")

    stripped = base.strip()

    if stripped != "GBP":
        raise ValueError("base must be GBP")

    return stripped
        

def check_quote(quote: str | None) -> str:

    if not isinstance(quote, str):
        raise ValueError("quote must be a string")
    
    stripped = quote.strip()

    if stripped != "KRW":
        raise ValueError("quote must be KRW")

    return stripped

def rate_to_decimal(raw_rate : int | float | None) -> Decimal:

    if isinstance(raw_rate, bool):
        raise ValueError("rate cannot be a boolean")

    if not isinstance(raw_rate, (int, float)):
        raise ValueError("rate must be int or float")

    try:
        parsed = Decimal(str(raw_rate))
    except (InvalidOperation) as e:
        raise ValueError("decimal conversion unsuccessful") from e
    
    if not parsed.is_finite():
        raise ValueError("rate must be finite") 
    if parsed <= 0:
        raise ValueError("rate must be greater than 0") 
    return parsed


def transform_rate(data: dict) -> dict:
    """Validate an API response and return a warehouse-ready record."""
    if not isinstance(data, dict):
            raise ValueError("API response must be a dictionary")

    # get safely retrieves by not raising an error if key does not exist 
    date_cleaned = clean_date(data.get("date"))
    checked_base = check_base(data.get("base"))
    checked_quote = check_quote(data.get("quote"))
    checked_rate = rate_to_decimal(data.get("rate"))

    return {
        "rate_date" : date_cleaned,
        "base_currency" : checked_base,
        "quote_currency" : checked_quote,
        "rate" : checked_rate
    }