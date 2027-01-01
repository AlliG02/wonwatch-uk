-- Run this entire script against exchange_rates_db.
-- Windows cover calendar days and average only published observations.
CREATE OR REPLACE VIEW public.wonwatch_metrics AS
WITH observations AS (
    SELECT rate_date, rate,
           lag(rate) OVER (ORDER BY rate_date) AS previous_rate,
           lag(rate_date) OVER (ORDER BY rate_date) AS previous_date,
           min(rate_date) OVER () AS first_date
    FROM public.exchange_rates
    WHERE base_currency = 'GBP' AND quote_currency = 'KRW'
), rolling AS (
    SELECT *,
           avg(rate) OVER last7 AS mean_7,
           avg(rate) OVER last30 AS mean_30,
           avg(rate) OVER last90 AS mean_90,
           min(rate) OVER last30 AS min_30,
           max(rate) OVER last30 AS max_30
    FROM observations
    WINDOW
        last7 AS (ORDER BY rate_date::timestamp RANGE BETWEEN INTERVAL '6 days' PRECEDING AND CURRENT ROW),
        last30 AS (ORDER BY rate_date::timestamp RANGE BETWEEN INTERVAL '29 days' PRECEDING AND CURRENT ROW),
        last90 AS (ORDER BY rate_date::timestamp RANGE BETWEEN INTERVAL '89 days' PRECEDING AND CURRENT ROW)
), metrics AS (
    SELECT r.rate_date, r.rate, r.previous_date,
           r.rate - r.previous_rate AS change_1,
           100 * (r.rate - r.previous_rate) / nullif(r.previous_rate, 0) AS pct_1,
           w.rate_date AS comparison_date_7,
           r.rate - w.rate AS change_7,
           100 * (r.rate - w.rate) / nullif(w.rate, 0) AS pct_7,
           m.rate_date AS comparison_date_30,
           r.rate - m.rate AS change_30,
           100 * (r.rate - m.rate) / nullif(m.rate, 0) AS pct_30,
           CASE WHEN r.rate_date - r.first_date >= 6 THEN r.mean_7 END AS avg_7,
           CASE WHEN r.rate_date - r.first_date >= 29 THEN r.mean_30 END AS avg_30,
           CASE WHEN r.rate_date - r.first_date >= 89 THEN r.mean_90 END AS avg_90,
           CASE WHEN r.rate_date - r.first_date >= 29 THEN r.min_30 END AS low_30,
           CASE WHEN r.rate_date - r.first_date >= 29 THEN r.max_30 END AS high_30,
           CASE WHEN r.rate_date - r.first_date >= 29 THEN v.typical_move END AS volatility_30
    FROM rolling AS r
    LEFT JOIN LATERAL (
        SELECT rate_date, rate FROM public.exchange_rates
        WHERE base_currency = 'GBP' AND quote_currency = 'KRW'
          AND rate_date <= r.rate_date - 7
        ORDER BY rate_date DESC LIMIT 1
    ) AS w ON true
    LEFT JOIN LATERAL (
        SELECT rate_date, rate FROM public.exchange_rates
        WHERE base_currency = 'GBP' AND quote_currency = 'KRW'
          AND rate_date <= r.rate_date - 30
        ORDER BY rate_date DESC LIMIT 1
    ) AS m ON true
    LEFT JOIN LATERAL (
        SELECT avg(abs(o.rate - o.previous_rate)) AS typical_move
        FROM observations AS o
        WHERE o.rate_date BETWEEN r.rate_date - 29 AND r.rate_date
          AND o.previous_date >= r.rate_date - 29
    ) AS v ON true
)
SELECT *,
       rate - avg_7 AS vs_avg_7,
       rate - avg_30 AS vs_avg_30,
       rate - avg_90 AS vs_avg_90,
       CASE WHEN high_30 = low_30 THEN 50
            ELSE 100 * (rate - low_30) / nullif(high_30 - low_30, 0)
       END AS range_position_30,
       CASE WHEN avg_30 IS NULL THEN 'insufficient'
            WHEN round(rate - avg_30, 2) > 0 THEN 'above'
            WHEN round(rate - avg_30, 2) < 0 THEN 'below'
            ELSE 'inline'
       END AS signal_30
FROM metrics;
