from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class TopKItem(BaseModel):
    label: str
    score: float

class InferenceResponse(BaseModel):
    id: str
    model_name: str
    topk: List[TopKItem]

class InferenceDetail(BaseModel):
    id: str
    original_filename: str
    saved_path: str
    model_name: str
    topk: List[TopKItem]
    created_at: str

class InferenceListResponse(BaseModel):
    items: List[InferenceDetail]
    skip: int
    limit: int
    count: int