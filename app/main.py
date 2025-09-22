import logging
from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse
from motor.motor_asyncio import AsyncIOMotorClient

from .celery_worker import scrape_and_save
from .models import MONGO_COLLECTION, QuoteOut, QuotesResponse
from .settings import settings

logging.basicConfig(
    level=logging.INFO, format="[%(levelname)s] %(asctime)s %(name)s: %(message)s"
)
logger = logging.getLogger(__name__)

app = FastAPI(title="Quotes Scraper Service")


@app.on_event("startup")
async def startup_db_client():
    mongo_uri = f"mongodb://{settings.MONGO_HOST}:{settings.MONGO_PORT}/"
    app.state.mongo_client = AsyncIOMotorClient(mongo_uri)
    app.state.db = app.state.mongo_client[settings.MONGO_DB]
    logger.info(
        "Connected to MongoDB at %s:%s", settings.MONGO_HOST, settings.MONGO_PORT
    )


@app.on_event("shutdown")
async def shutdown_db_client():
    app.state.mongo_client.close()
    logger.info("MongoDB connection closed")


@app.post("/parse-quotes-task")
async def start_scrape_task(
    max_pages: Optional[int] = Query(0, description="Limit pages to parse (0 = all)")
):
    """Start Celery task to scrape quotes. Returns task id"""
    try:
        task = scrape_and_save.apply_async(args=(max_pages,))
        logger.info("Started Celery task id=%s", task.id)
        return JSONResponse(status_code=202, content={"task_id": task.id})
    except Exception as e:
        logger.exception("Failed to launch scraping task: %s", e)
        raise HTTPException(status_code=500, detail="Failed to start task")


@app.get("/quotes", response_model=QuotesResponse)
async def get_quotes(
    author: Optional[str] = None, tag: Optional[str] = None, limit: int = 100
) -> QuotesResponse:
    """Get quotes from MongoDB with optional filtering"""
    db = app.state.db
    query = {}
    if author:
        query["author"] = {"$regex": author, "$options": "i"}
    if tag:
        query["tags"] = tag
    try:
        cursor = db[MONGO_COLLECTION].find(query).sort("added_at", -1).limit(limit)
        docs = await cursor.to_list(length=limit)
        if not docs:
            filters = []
            if author:
                filters.append(f"author='{author}'")
            if tag:
                filters.append(f"tag='{tag}'")
            filters_str = (
                "Нет цитат для условий: " + ", ".join(filters)
                if filters
                else "Нет цитат :("
            )

            return QuotesResponse(quotes=[], message=filters_str)
        result = [
            QuoteOut(
                **{
                    "author": d.get("author"),
                    "quote": d.get("quote"),
                    "tags": d.get("tags", []),
                    "added_at": d.get("added_at"),
                }
            )
            for d in docs
        ]
        return QuotesResponse(quotes=result)
    except Exception as e:
        logger.exception("Error fetching quotes: %s", e)
        raise HTTPException(status_code=500, detail="Error fetching quotes")
