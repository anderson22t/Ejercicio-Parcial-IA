from __future__ import annotations

from src.domain.entities import AnswerResponse, IndexingResult, Query
from src.domain.ports import (
    ChunkerPort,
    DocumentLoaderPort,
    LLMPort,
    RetrieverPort,
    VectorIndexerPort,
)


class IndexDocumentsUC:
    def __init__(
        self,
        loader: DocumentLoaderPort,
        chunker: ChunkerPort,
        indexer: VectorIndexerPort,
    ) -> None:
        self._loader = loader
        self._chunker = chunker
        self._indexer = indexer

    def execute(self, recreate: bool = False) -> IndexingResult:
        documents, failed = self._loader.load()
        chunks = self._chunker.chunk(documents)
        result = self._indexer.index(chunks=chunks, recreate=recreate)
        return IndexingResult(
            documents_read=len(documents),
            chunks_indexed=result.chunks_indexed,
            failed_documents=failed + result.failed_documents,
        )


class AskTutorUC:
    def __init__(
        self,
        retriever: RetrieverPort,
        llm_client: LLMPort,
        min_retrieval_score: float,
    ) -> None:
        self._retriever = retriever
        self._llm_client = llm_client
        self._min_retrieval_score = min_retrieval_score

    def execute(self, query: Query) -> AnswerResponse:
        retrieved = self._retriever.retrieve(query=query.text, top_k=query.top_k)

        if not retrieved:
            return AnswerResponse(
                answer=(
                    "No encontre evidencia suficiente en las fuentes indexadas. "
                    "Intenta reformular la pregunta o agrega mas material al corpus."
                ),
                sources=[],
                insufficient_evidence=True,
            )

        best_score = max(chunk.score for chunk in retrieved)
        insufficient = best_score < self._min_retrieval_score

        if insufficient:
            return AnswerResponse(
                answer=(
                    "El contexto recuperado no es lo bastante fuerte para responder con seguridad. "
                    "Necesito mas evidencia en el material indexado para darte una respuesta confiable."
                ),
                sources=_build_sources(retrieved),
                insufficient_evidence=True,
            )

        answer = self._llm_client.generate_answer(question=query.text, contexts=retrieved)
        return AnswerResponse(
            answer=answer,
            sources=_build_sources(retrieved),
            insufficient_evidence=False,
        )


def _build_sources(chunks: list) -> list[dict[str, str]]:
    seen: set[str] = set()
    sources: list[dict[str, str]] = []
    for chunk in chunks:
        source_file = str(chunk.metadata.get("source_file", "desconocido"))
        chunk_id = str(chunk.metadata.get("chunk_id", chunk.chunk_id))
        key = f"{source_file}::{chunk_id}"
        if key in seen:
            continue
        seen.add(key)
        sources.append({"source_file": source_file, "chunk_id": chunk_id})
    return sources
