from __future__ import annotations

from fastapi import FastAPI, HTTPException

from src.bootstrap import build_use_cases
from src.domain.entities import Query
from src.interfaces.schemas import AskRequest, AskResponse, IndexRequest, IndexResponse, SourceItem

app = FastAPI(title="Tutor Inteligente IA API", version="1.0.0")

INDEX_UC, ASK_UC = build_use_cases()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/index", response_model=IndexResponse)
def index_documents(payload: IndexRequest) -> IndexResponse:
    result = INDEX_UC.execute(recreate=payload.recreate)
    return IndexResponse(
        chunks_indexed=result.chunks_indexed,
        failed_documents=result.failed_documents,
    )


@app.post("/ask", response_model=AskResponse)
def ask_tutor(payload: AskRequest) -> AskResponse:
    try:
        response = ASK_UC.execute(Query(text=payload.query, top_k=payload.top_k))
        return AskResponse(
            answer=response.answer,
            insufficient_evidence=response.insufficient_evidence,
            sources=[SourceItem(**s) for s in response.sources],
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Error procesando consulta: {exc}") from exc
