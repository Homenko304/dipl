from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel


class TopicCreate(BaseModel):
    title: str
    description: Optional[str] = None
    category: Optional[str] = None


class TopicUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    cover_image_url: Optional[str] = None


class TopicReject(BaseModel):
    reason: Optional[str] = None


class SchemeShort(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class AttachmentShort(BaseModel):
    id: int
    file_url: str
    file_name: str
    file_type: str
    created_at: datetime

    model_config = {"from_attributes": True}


class PresentationShort(BaseModel):
    id: int
    title: str
    file_url: str
    file_name: str
    file_type: str
    created_at: datetime

    model_config = {"from_attributes": True}


class TopicResponse(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    category: Optional[str] = None
    cover_image_url: Optional[str] = None
    created_by_id: Optional[int] = None
    created_at: datetime
    status: str = "approved"
    rejection_reason: Optional[str] = None

    model_config = {"from_attributes": True}


class TopicDetailResponse(TopicResponse):
    schemes: List[SchemeShort] = []
    terms_count: int = 0
    attachments: List[AttachmentShort] = []
    presentations: List[PresentationShort] = []
