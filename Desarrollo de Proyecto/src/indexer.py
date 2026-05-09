from __future__ import annotations

import argparse

from src.bootstrap import build_use_cases


def main() -> None:
    parser = argparse.ArgumentParser(description="Indexa documentos del curso en ChromaDB")
    parser.add_argument(
        "--recreate",
        action="store_true",
        help="Elimina y reconstruye la coleccion antes de indexar",
    )
    args = parser.parse_args()

    index_uc, _ = build_use_cases()
    result = index_uc.execute(recreate=args.recreate)

    print("Indexacion finalizada")
    print(f"- Chunks indexados: {result.chunks_indexed}")
    if result.failed_documents:
        print(f"- Fallos: {len(result.failed_documents)}")
        for failed in result.failed_documents:
            print(f"  * {failed}")


if __name__ == "__main__":
    main()
