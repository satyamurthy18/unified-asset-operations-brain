import uuid
from pathlib import Path

import fitz

from models.document import Document, DocumentMetadata
from services.ingestion.parser import DocumentParser


class PDFParser(DocumentParser):
    """
    Parses PDF documents using PyMuPDF.
    """

    def parse(self, file_path: str) -> Document:
        pdf = fitz.open(file_path)

        text_parts = []

        for page in pdf:
            text = page.get_text("text")
            if text:
                text_parts.append(text)

        metadata = DocumentMetadata(
            page_count=len(pdf),
            source_type="pdf",
            file_size=Path(file_path).stat().st_size,
        )

        pdf.close()

        return Document(
            id=str(uuid.uuid4()),
            name=Path(file_path).name,
            text="\n".join(text_parts),
            metadata=metadata,
        )