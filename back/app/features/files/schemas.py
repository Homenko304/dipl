from datetime import datetime
from pydantic import BaseModel


class AttachmentResponse(BaseModel):
    id: int
    topic_id: int
    file_url: str
    file_name: str
    file_type: str
    created_at: datetime

    model_config = {"from_attributes": True}


class CoverResponse(BaseModel):
    cover_image_url: str
