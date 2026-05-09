from __future__ import annotations

from pathlib import Path

import chromadb
import requests

# from openai import OpenAI

from src.config import AppConfig
from src.domain.entities import DocumentChunk, IndexingResult, RetrievedChunk


class ChromaVectorService:
    def __init__(self, config: AppConfig) -> None:
        self._config = config
        self._client = chromadb.PersistentClient(path=str(Path(config.chroma_path)))
        self._session = requests.Session()
        # self._openai = OpenAI()

    def index(self, chunks: list[DocumentChunk], recreate: bool = False) -> IndexingResult:
        try:
            collection = self._get_collection(recreate=recreate)
            if chunks:
                embeddings = self._embed_texts([chunk.text for chunk in chunks])
                collection.upsert(
                    ids=[chunk.chunk_id for chunk in chunks],
                    embeddings=embeddings,
                    documents=[chunk.text for chunk in chunks],
                    metadatas=[chunk.metadata for chunk in chunks],
                )

            return IndexingResult(documents_read=0, chunks_indexed=len(chunks), failed_documents=[])
        except Exception as exc:
            return IndexingResult(
                documents_read=0,
                chunks_indexed=0,
                failed_documents=[f"indexing_error: {exc}"],
            )

    def retrieve(self, query: str, top_k: int) -> list[RetrievedChunk]:
        collection = self._get_collection(recreate=False)
        query_embedding = self._embed_texts([query])[0]
        result = collection.query(query_embeddings=[query_embedding], n_results=top_k)

        ids = result.get("ids", [[]])[0]
        docs = result.get("documents", [[]])[0]
        metadatas = result.get("metadatas", [[]])[0]
        distances = result.get("distances", [[]])[0]

        items: list[RetrievedChunk] = []
        for chunk_id, text, metadata, distance in zip(ids, docs, metadatas, distances):
            score = 1.0 / (1.0 + float(distance or 0.0))
            items.append(
                RetrievedChunk(
                    chunk_id=str(chunk_id),
                    text=str(text),
                    score=score,
                    metadata=dict(metadata or {}),
                )
            )

        return items

    def _embed_texts(self, texts: list[str]) -> list[list[float]]:
        # OpenAI version kept for reference:
        # response = self._openai.embeddings.create(model=self._config.embedding_model, input=texts)
        # return [item.embedding for item in response.data]

        payload = {
            "model": self._config.embedding_model,
            "prompt": "",
        }
        embeddings: list[list[float]] = []
        for text in texts:
            payload["prompt"] = text
            response = self._session.post(
                f"{self._config.ollama_base_url}/api/embeddings",
                json=payload,
                timeout=120,
            )
            response.raise_for_status()
            data = response.json()
            vector = data.get("embedding")
            if not vector:
                raise ValueError("Ollama no devolvio embedding para el texto enviado")
            embeddings.append(vector)
        return embeddings

    def _get_collection(self, recreate: bool) -> chromadb.Collection:
        if recreate:
            try:
                self._client.delete_collection(name=self._config.chroma_collection)
            except Exception:
                pass
        return self._client.get_or_create_collection(name=self._config.chroma_collection)
