from datetime import date
from decimal import Decimal
import pytest

from src.transform import transform_rate


def test_transform_valid_rate():
    raw_data = {
        "date": "2026-12-14",
        "base": "GBP",
        "quote": "KRW",
        "rate": 1900.25,
    }

    result = transform_rate(raw_data)

    assert result == {
        "rate_date": date(2026, 12, 14),
        "base_currency": "GBP",
        "quote_currency": "KRW",
        "rate": Decimal("1900.25"),
    }

def test_transform_rejects_string_rate():
    raw_data = {
        "date": "2026-12-14",
        "base": "GBP",
        "quote": "KRW",
        "rate": "1900.25",
    }
    # checks error is raised
    with pytest.raises(ValueError, match="rate must be int or float"):
        transform_rate(raw_data)

def test_transform_rejects_negative_rate():
    raw_data = {
        "date": "2026-12-14",
        "base": "GBP",
        "quote": "KRW",
        "rate": -1900.25,
    }
    # checks error is raised
    with pytest.raises(ValueError, match="rate must be greater than 0"):
        transform_rate(raw_data)

def test_transform_rejects_zero_rate():
    raw_data = {
        "date": "2026-12-14",
        "base": "GBP",
        "quote": "KRW",
        "rate": 0,
    }
    # checks error is raised
    with pytest.raises(ValueError, match="rate must be greater than 0"):
        transform_rate(raw_data)

def test_transform_rejects_boolean_rate():
    raw_data = {
        "date": "2026-12-14",
        "base": "GBP",
        "quote": "KRW",
        "rate": True,
    }
    # checks error is raised
    with pytest.raises(ValueError, match="rate cannot be a boolean"):
        transform_rate(raw_data)

def test_transform_rejects_nan_rate():
    raw_data = {
        "date": "2026-12-14",
        "base": "GBP",
        "quote": "KRW",
        "rate": float("nan"),
    }
    # checks error is raised
    with pytest.raises(ValueError, match="rate must be finite"):
        transform_rate(raw_data)

def test_transform_rejects_infinite_rate():
    raw_data = {
        "date": "2026-12-14",
        "base": "GBP",
        "quote": "KRW",
        "rate": float("inf"),
    }
    # checks error is raised
    with pytest.raises(ValueError, match="rate must be finite"):
        transform_rate(raw_data)

def test_transform_rejects_missing_rate():
    raw_data = {
        "date": "2026-12-14",
        "base": "GBP",
        "quote": "KRW",
    }

    with pytest.raises(ValueError, match="rate must be int or float"):
        transform_rate(raw_data)

def test_transform_rejects_invalid_date():
    raw_data = {
        "date": "2026-02-30",
        "base": "GBP",
        "quote": "KRW",
        "rate": 1900.25,
    }

    with pytest.raises(ValueError, match="date must be a valid ISO date"):
        transform_rate(raw_data)

def test_transform_rejects_none_date():
    raw_data = {
        "date": None,
        "base": "GBP",
        "quote": "KRW",
        "rate": 1900.25,
    }

    with pytest.raises(ValueError, match="Date must be a string"):
        transform_rate(raw_data)