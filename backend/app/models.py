from pydantic import BaseModel, Field
from typing import List, Optional

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1)
    session_id: Optional[str] = Field(default="default")

class SourceItem(BaseModel):
    source: str
    preview: str

class ChatResponse(BaseModel):
    answer: str
    session_id: str
    used_tool: Optional[str] = None
    sources: List[SourceItem] = []
