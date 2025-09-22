from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class QuoteInDB(BaseModel):
    author: str = Field(..., example="Albert Einstein")
    quote: str = Field(..., example="Life is like riding a bicycle.")
    tags: List[str] = Field(default_factory=list)
    added_at: datetime = Field(default_factory=lambda: datetime.now(datetime.UTC))


class QuoteOut(BaseModel):
    author: str
    quote: str
    tags: List[str]
    added_at: datetime


class QuotesResponse(BaseModel):
    quotes: List[QuoteOut]
    message: Optional[str] = None


MONGO_COLLECTION = "quotes"
