from __future__ import annotations

from typing import Protocol

from src.domain.entities import (
    DocumentChunk,
    IndexingResult,
    RetrievedChunk,
    SourceDocument,
)


class DocumentLoaderPort(Protocol):
    def load(self) -> tuple[list[SourceDocument], list[str]]:
        ...


class ChunkerPort(Protocol):
    def chunk(self, documents: list[SourceDocument]) -> list[DocumentChunk]:
        ...


class VectorIndexerPort(Protocol):
    def index(self, chunks: list[DocumentChunk], recreate: bool = False) -> IndexingResult:
        ...


class RetrieverPort(Protocol):
    def retrieve(self, query: str, top_k: int) -> list[RetrievedChunk]:
        ...


class LLMPort(Protocol):
    def generate_answer(self, question: str, contexts: list[RetrievedChunk]) -> str:
        ...
