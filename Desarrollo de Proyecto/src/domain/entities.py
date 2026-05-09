from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class SourceDocument:
    source_file: str
    doc_type: str
    section_or_rule: str
    content: str
    topic: str = "ia"


@dataclass(frozen=True)
class DocumentChunk:
    chunk_id: str
    text: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class RetrievedChunk:
    chunk_id: str
    text: str
    score: float
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Query:
    text: str
    top_k: int = 4


@dataclass(frozen=True)
class IndexingResult:
    documents_read: int
    chunks_indexed: int
    failed_documents: list[str]


@dataclass(frozen=True)
class AnswerResponse:
    answer: str
    sources: list[dict[str, str]]
    insufficient_evidence: bool
