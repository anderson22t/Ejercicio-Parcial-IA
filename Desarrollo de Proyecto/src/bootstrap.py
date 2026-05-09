from __future__ import annotations

from src.application.use_cases import AskTutorUC, IndexDocumentsUC
from src.config import load_config
from src.infrastructure.chunking import HybridChunker
from src.infrastructure.llm_client import OllamaLLMClient
from src.infrastructure.loaders import LocalCourseDocumentLoader
from src.infrastructure.vector_store import ChromaVectorService


def build_use_cases() -> tuple[IndexDocumentsUC, AskTutorUC]:
    config = load_config()

    loader = LocalCourseDocumentLoader(source_dir=config.source_dir)
    chunker = HybridChunker(
        chunk_size=config.chunk_size,
        chunk_overlap=config.chunk_overlap,
        prolog_chunk_size=config.prolog_chunk_size,
    )
    vector_service = ChromaVectorService(config=config)
    llm_client = OllamaLLMClient(config=config)

    index_uc = IndexDocumentsUC(loader=loader, chunker=chunker, indexer=vector_service)
    ask_uc = AskTutorUC(
        retriever=vector_service,
        llm_client=llm_client,
        min_retrieval_score=config.min_retrieval_score,
    )
    return index_uc, ask_uc
