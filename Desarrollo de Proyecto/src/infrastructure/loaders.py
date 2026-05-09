from __future__ import annotations

from pathlib import Path

import fitz

from src.domain.entities import SourceDocument


class LocalCourseDocumentLoader:
    SUPPORTED_EXTENSIONS = {".pdf", ".pl", ".txt"}

    def __init__(self, source_dir: Path) -> None:
        self._source_dir = source_dir

    def load(self) -> tuple[list[SourceDocument], list[str]]:
        documents: list[SourceDocument] = []
        failed: list[str] = []

        for path in sorted(self._source_dir.rglob("*")):
            if not path.is_file() or path.suffix.lower() not in self.SUPPORTED_EXTENSIONS:
                continue

            try:
                if path.suffix.lower() == ".pdf":
                    documents.extend(self._load_pdf(path))
                else:
                    documents.append(self._load_plain_text(path))
            except Exception:
                failed.append(str(path))

        return documents, failed

    def _load_pdf(self, path: Path) -> list[SourceDocument]:
        pages: list[SourceDocument] = []
        with fitz.open(path) as pdf_doc:
            for i, page in enumerate(pdf_doc, start=1):
                text = page.get_text("text").strip()
                if not text:
                    continue
                pages.append(
                    SourceDocument(
                        source_file=str(path),
                        doc_type="pdf",
                        section_or_rule=f"page_{i}",
                        content=text,
                    )
                )
        return pages

    def _load_plain_text(self, path: Path) -> SourceDocument:
        text = path.read_text(encoding="utf-8", errors="ignore").strip()
        doc_type = "prolog" if path.suffix.lower() == ".pl" else "txt"
        section = "rules" if doc_type == "prolog" else "body"

        return SourceDocument(
            source_file=str(path),
            doc_type=doc_type,
            section_or_rule=section,
            content=text,
        )
