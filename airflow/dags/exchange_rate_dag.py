from datetime import timedelta

import pendulum
from airflow.sdk import dag, task


@dag(
    dag_id="gbp_krw_exchange_rate",
    schedule="0 9 * * *",
    start_date=pendulum.datetime(2026, 12, 1, tz="Asia/Seoul"),
    catchup=False,
    max_active_runs=1,
    tags=["exchange-rates"],
)
def exchange_rate_pipeline():

    @task(retries=2, retry_delay=timedelta(minutes=5))
    def run_pipeline():
        from src.main import main

        main()

    run_pipeline()


exchange_rate_pipeline()