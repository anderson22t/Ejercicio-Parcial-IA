from __future__ import annotations

import hashlib

from src.domain.entities import DocumentChunk, SourceDocument


class HybridChunker:
    def __init__(
        self,
        chunk_size: int,
        chunk_overlap: int,
        prolog_chunk_size: int,
    ) -> None:
        self._chunk_size = chunk_size
        self._chunk_overlap = chunk_overlap
        self._prolog_chunk_size = prolog_chunk_size

    def chunk(self, documents: list[SourceDocument]) -> list[DocumentChunk]:
        chunks: list[DocumentChunk] = []

        for doc in documents:
            if not doc.content.strip():
                continue

            if doc.doc_type == "prolog":
                chunks.extend(self._chunk_prolog(doc))
            else:
                chunks.extend(self._chunk_text(doc))

        return chunks

    def _chunk_text(self, doc: SourceDocument) -> list[DocumentChunk]:
        text_chunks = _word_window_chunk(
            text=doc.content,
            chunk_size=self._chunk_size,
            overlap=self._chunk_overlap,
        )
        return [
            self._build_chunk(doc=doc, text=chunk_text, index=i)
            for i, chunk_text in enumerate(text_chunks)
            if chunk_text.strip()
        ]

    def _chunk_prolog(self, doc: SourceDocument) -> list[DocumentChunk]:
        rules = [line.strip() for line in doc.content.splitlines() if line.strip()]
        chunks: list[DocumentChunk] = []
        buffer: list[str] = []
        token_count = 0
        chunk_index = 0

        for rule in rules:
            rule_tokens = len(rule.split())
            if token_count + rule_tokens > self._prolog_chunk_size and buffer:
                chunk_text = "\n".join(buffer)
                chunks.append(self._build_chunk(doc=doc, text=chunk_text, index=chunk_index))
                chunk_index += 1
                buffer = []
                token_count = 0

            buffer.append(rule)
            token_count += rule_tokens

        if buffer:
            chunk_text = "\n".join(buffer)
            chunks.append(self._build_chunk(doc=doc, text=chunk_text, index=chunk_index))

        return chunks

    def _build_chunk(self, doc: SourceDocument, text: str, index: int) -> DocumentChunk:
        digest = hashlib.sha1(f"{doc.source_file}-{doc.section_or_rule}-{index}".encode("utf-8")).hexdigest()[:12]
        chunk_id = f"chunk_{digest}"

        metadata = {
            "source_file": doc.source_file,
            "doc_type": doc.doc_type,
            "topic": doc.topic,
            "section_or_rule": doc.section_or_rule,
            "chunk_id": chunk_id,
        }

        return DocumentChunk(chunk_id=chunk_id, text=text, metadata=metadata)


def _word_window_chunk(text: str, chunk_size: int, overlap: int) -> list[str]:
    words = text.split()
    if not words:
        return []

    chunks: list[str] = []
    start = 0
    step = max(chunk_size - overlap, 1)

    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunks.append(" ".join(words[start:end]))
        if end >= len(words):
            break
        start += step

    return chunks
