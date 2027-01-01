import logging
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from urllib.parse import urlencode

from src.extract import fetch_history
from src.transform import transform_rate
from src.load import load_many
from src.alert import check_rate_alert
from src.export_dashboard import export_dashboard

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger(__name__)


def main() -> None:
    try:
        today = datetime.now(timezone.utc).date()
        start_date = today - timedelta(days=455)

        parameters = urlencode({
            "base": "GBP",
            "quotes": "KRW",
            "from": start_date.isoformat(),
            "to": today.isoformat(),
        })
        url = f"https://api.frankfurter.dev/v2/rates?{parameters}"

        logger.info("Fetching historical rates from %s", start_date)
        raw_rates = fetch_history(url)

        logger.info("Validating %s records", len(raw_rates))
        cleaned_rates = [
            transform_rate(record)
            for record in raw_rates
        ]
        cleaned_rates.sort(key=lambda record: record["rate_date"])

        logger.info("Loading validated records into PostgreSQL")
        load_many(cleaned_rates)
        
        logger.info("Exporting dashboard snapshot")
        export_dashboard()

        latest = cleaned_rates[-1]
        threshold = Decimal("1900")

        if check_rate_alert(latest["rate"], threshold):
            logger.info(
                "Target reached: GBP/KRW rate %s meets or exceeds %s",
                latest["rate"],
                threshold,
            )

        logger.info(
            "Pipeline completed successfully: %s records, %s to %s",
            len(cleaned_rates),
            cleaned_rates[0]["rate_date"],
            latest["rate_date"],
        )

    except Exception:
        logger.exception("Pipeline failed")
        raise


if __name__ == "__main__":
    main()