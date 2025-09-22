import os

from pydantic import BaseSettings


class Settings(BaseSettings):
    MONGO_HOST: str = os.getenv("MONGO_HOST", "localhost")
    MONGO_PORT: int = int(os.getenv("MONGO_PORT", 27017))
    MONGO_DB: str = os.getenv("MONGO_DB", "quotesdb")
    REDIS_BROKER: str = os.getenv("REDIS_BROKER", "redis://redis:6379/0")
    CELERY_BACKEND: str = os.getenv("CELERY_BACKEND", "redis://redis:6379/0")


settings = Settings()
