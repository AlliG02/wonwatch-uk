"""load transformed API response into PostgreSQL"""
import psycopg
import os

DB_CONNINFO = os.environ["DATABASE_URL"]

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS exchange_rates (
    rate_date DATE NOT NULL,
    base_currency VARCHAR(3) NOT NULL,
    quote_currency VARCHAR(3) NOT NULL,
    rate NUMERIC(18, 6) NOT NULL,
    PRIMARY KEY (rate_date, base_currency, quote_currency)
);
"""

INSERT_RATE_SQL = """
INSERT INTO exchange_rates (rate_date, base_currency, quote_currency, rate)
VALUES (%(rate_date)s, %(base_currency)s, %(quote_currency)s, %(rate)s)
ON CONFLICT (rate_date, base_currency, quote_currency)
DO UPDATE SET rate = EXCLUDED.rate;
"""

def load_many(records: list[dict]) -> None:
    """Upsert a batch of exchange rates in one transaction."""
    if not records:
        raise ValueError("No exchange rates to load")

    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        with conn.cursor() as cur:
            cur.execute(CREATE_TABLE_SQL)
            cur.executemany(INSERT_RATE_SQL, records)


def load(cleaned_data: dict) -> None:
    """Load one record, preserving the existing interface."""
    load_many([cleaned_data])