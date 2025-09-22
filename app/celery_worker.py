import logging
import os
from datetime import datetime

from celery import Celery
from pymongo import MongoClient

from .scraper import iterate_all_quotes
from .settings import settings

logger = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.INFO, format="[%(levelname)s] %(asctime)s %(name)s: %(message)s"
)

REDIS_BROKER = os.getenv("REDIS_BROKER", settings.REDIS_BROKER)
CELERY_BACKEND = os.getenv("CELERY_BACKEND", settings.CELERY_BACKEND)

celery_app = Celery("quotes_scraper", broker=REDIS_BROKER, backend=CELERY_BACKEND)


@celery_app.task(bind=True, name="tasks.scrape_and_save")
def scrape_and_save(self, max_pages: int = 0):
    """Celery task to scrape quotes and save to MongoDB."""
    logger.info("Task started: max_pages=%s", max_pages)
    mongo_uri = f"mongodb://{os.getenv('MONGO_HOST', settings.MONGO_HOST)}:{os.getenv('MONGO_PORT', settings.MONGO_PORT)}/"
    client = MongoClient(mongo_uri)
    db = client[os.getenv("MONGO_DB", settings.MONGO_DB)]
    coll = db["quotes"]

    try:
        quotes = iterate_all_quotes(max_pages=max_pages)
        inserted = 0
        for q in quotes:
            doc = {
                "author": q["author"],
                "quote": q["quote"],
                "tags": q.get("tags", []),
                "added_at": datetime.utcnow(),
            }
            try:
                # avoid duplicates by checking quote text + author
                existing = coll.find_one(
                    {"author": doc["author"], "quote": doc["quote"]}
                )
                if existing:
                    logger.debug("Skipping existing quote: %s", doc["quote"][:50])
                    continue
                coll.insert_one(doc)
                inserted += 1
                logger.info("Inserted quote: %s", doc["quote"][:60])
            except Exception as e:
                logger.exception("Failed to insert doc: %s", e)
        logger.info("Task finished. Inserted %d new quotes.", inserted)
        return {"inserted": inserted, "total_fetched": len(quotes)}
    except Exception as exc:
        logger.exception("Task failed: %s", exc)
        raise self.retry(exc=exc, countdown=10, max_retries=3)
