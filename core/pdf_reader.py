from typing import Dict, List


class PdfReader:
    def __init__(self, pdf_path: str):
        self.pdf_path = pdf_path

    def read(self) -> Dict[str, List[dict]]:
        try:
            import fitz  # type: ignore
        except Exception as exc:  # pragma: no cover - depende del entorno
            raise ImportError(
                "Para leer PDF instala PyMuPDF:\n"
                "pip install PyMuPDF"
            ) from exc

        doc = fitz.open(self.pdf_path)
        pages = []

        for idx, page in enumerate(doc):
            pages.append(
                {
                    "page_number": idx + 1,
                    "text": page.get_text("text"),
                }
            )

        return {
            "page_count": len(pages),
            "pages": pages,
        }
