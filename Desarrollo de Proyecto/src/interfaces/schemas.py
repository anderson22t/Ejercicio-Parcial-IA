from __future__ import annotations

from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    query: str = Field(min_length=3, max_length=1200)
    top_k: int = Field(default=4, ge=1, le=10)


class SourceItem(BaseModel):
    source_file: str
    chunk_id: str


class AskResponse(BaseModel):
    answer: str
    sources: list[SourceItem]
    insufficient_evidence: bool


class IndexRequest(BaseModel):
    recreate: bool = False


class IndexResponse(BaseModel):
    chunks_indexed: int
    failed_documents: list[str]
