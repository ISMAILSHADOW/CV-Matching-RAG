from pydantic import BaseModel, Field
from typing import List

class QueryRequest(BaseModel):
    query: str
    top_k: int = Field(default=3, ge=1, le=10, description="Number of CV chunks to retrieve (1-10)")
    provider: str = "groq"

class SourceChunk(BaseModel):
    file_name: str
    text: str

class QueryResponse(BaseModel):
    answer: str
    sources: List[SourceChunk]