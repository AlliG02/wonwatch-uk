import logging

from extract import fetch_rate
from transform import transform_rate
from load import load
from alert import check_rate_alert
from decimal import Decimal

EXCHANGE_RATE_URL = "https://api.frankfurter.dev/v2/rate/gbp/krw"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger(__name__)

def main() -> None:
    try:
        logger.info("Extracting exchange rate")
        data = fetch_rate(EXCHANGE_RATE_URL)

        logger.info("Transforming exchange rate")
        cleaned_data = transform_rate(data)

        logger.info("Loading exchange rate into PostgreSQL")
        load(cleaned_data)

        threshold = Decimal("1900")

        if check_rate_alert(cleaned_data.get("rate"), threshold):
               logger.info(
                    "Target reached: GBP/KRW rate %s meets or exceeds %s",
                    cleaned_data.get("rate"),
                    threshold
                )

        logger.info("Pipeline completed successfully")
    except Exception:
        logger.exception("Pipeline failed")
        raise

if __name__ == "__main__":
    main()