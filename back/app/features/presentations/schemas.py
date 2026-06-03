from datetime import datetime
from pydantic import BaseModel


class PresentationResponse(BaseModel):
    id: int
    topic_id: int
    title: str
    file_url: str
    file_name: str
    file_type: str
    created_at: datetime

    model_config = {"from_attributes": True}
