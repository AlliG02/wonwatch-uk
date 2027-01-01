import os
from pathlib import Path

import psycopg


def export_dashboard() -> None:
    sql = """
    SELECT jsonb_build_object(
        'generated_at', to_char(
            statement_timestamp() AT TIME ZONE 'UTC',
            'YYYY-MM-DD"T"HH24:MI:SS"Z"'
        ),
        'rates', jsonb_agg(to_jsonb(m) ORDER BY m.rate_date)
    )::text
    FROM public.wonwatch_metrics AS m
    HAVING count(*) > 0;
    """

    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        row = conn.execute(sql).fetchone()

    if row is None:
        raise ValueError("No exchange-rate metrics to export")

    destination = Path(__file__).resolve().parent.parent / "docs" / "rates.json"
    destination.parent.mkdir(parents=True, exist_ok=True)

    temporary = destination.with_suffix(".tmp")
    temporary.write_text(row[0], encoding="utf-8")
    temporary.replace(destination)


if __name__ == "__main__":
    export_dashboard()