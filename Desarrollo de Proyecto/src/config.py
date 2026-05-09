from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass(frozen=True)
class AppConfig:
    source_dir: Path
    chroma_path: Path
    chroma_collection: str
    ollama_base_url: str
    embedding_model: str
    llm_model: str
    chunk_size: int
    chunk_overlap: int
    prolog_chunk_size: int
    default_top_k: int
    min_retrieval_score: float


def load_config() -> AppConfig:
    load_dotenv()
    project_root = Path(__file__).resolve().parents[1]

    source_dir = Path(os.getenv("SOURCE_DIR", "./data/sources"))
    chroma_path = Path(os.getenv("CHROMA_PATH", "./data/chroma_db"))

    if not source_dir.is_absolute():
        source_dir = project_root / source_dir
    if not chroma_path.is_absolute():
        chroma_path = project_root / chroma_path

    source_dir.mkdir(parents=True, exist_ok=True)
    chroma_path.mkdir(parents=True, exist_ok=True)

    return AppConfig(
        source_dir=source_dir,
        chroma_path=chroma_path,
        chroma_collection=os.getenv("CHROMA_COLLECTION", "tutor_ia_chunks"),
        ollama_base_url=os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434"),
        embedding_model=os.getenv("EMBEDDING_MODEL", "llama3.1"),
        llm_model=os.getenv("LLM_MODEL", "llama3.1"),
        chunk_size=int(os.getenv("CHUNK_SIZE", "800")),
        chunk_overlap=int(os.getenv("CHUNK_OVERLAP", "120")),
        prolog_chunk_size=int(os.getenv("PROLOG_CHUNK_SIZE", "420")),
        default_top_k=int(os.getenv("TOP_K", "4")),
        min_retrieval_score=float(os.getenv("MIN_RETRIEVAL_SCORE", "0.2")),
    )
