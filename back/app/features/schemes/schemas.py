from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel


class NodeSchema(BaseModel):
    id: str
    x: float
    y: float
    label: str
    type: str  # unit / position / action / area
    description: Optional[str] = None
    color: Optional[str] = None


class EdgeSchema(BaseModel):
    id: str
    source: str
    target: str
    label: Optional[str] = None


class NodesDataSchema(BaseModel):
    nodes: List[NodeSchema]
    edges: List[EdgeSchema]


class SchemeCreate(BaseModel):
    title: str
    description: Optional[str] = None
    nodes_data: NodesDataSchema


class SchemeUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    nodes_data: Optional[NodesDataSchema] = None


class SchemeResponse(BaseModel):
    id: int
    topic_id: int
    title: str
    description: Optional[str] = None
    nodes_data: dict
    created_at: datetime

    model_config = {"from_attributes": True}
