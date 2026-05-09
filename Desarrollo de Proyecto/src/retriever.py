from __future__ import annotations

import argparse

from src.bootstrap import build_use_cases
from src.config import load_config
from src.domain.entities import Query


def main() -> None:
    config = load_config()

    parser = argparse.ArgumentParser(description="Consulta el Tutor Inteligente por CLI")
    parser.add_argument("--query", required=True, help="Pregunta del estudiante")
    parser.add_argument("--top-k", type=int, default=config.default_top_k, help="Cantidad de chunks")
    args = parser.parse_args()

    _, ask_uc = build_use_cases()
    response = ask_uc.execute(Query(text=args.query, top_k=args.top_k))

    print("\nRespuesta:\n")
    print(response.answer)
    print("\nFuentes usadas:")
    for source in response.sources:
        print(f"- {source['source_file']} ({source['chunk_id']})")
    print(f"\nInsufficient evidence: {response.insufficient_evidence}")


if __name__ == "__main__":
    main()
