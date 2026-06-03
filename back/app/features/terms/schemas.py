from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class TermCreate(BaseModel):
    title: str
    definition: str
    topic_id: Optional[int] = None


class TermUpdate(BaseModel):
    title: Optional[str] = None
    definition: Optional[str] = None
    topic_id: Optional[int] = None


class TermResponse(BaseModel):
    id: int
    title: str
    definition: str
    topic_id: Optional[int] = None
    created_at: datetime

    model_config = {"from_attributes": True}
