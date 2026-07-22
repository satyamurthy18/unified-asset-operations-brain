import uuid
from pathlib import Path

from docx import Document as WordDocument
from openpyxl import load_workbook

from models.document import Document, DocumentMetadata
from services.ingestion.parser import DocumentParser


class OfficeParser(DocumentParser):
    """
    Parser for Microsoft Office documents (.docx and .xlsx).
    """

    def parse(self, file_path: str) -> Document:
        suffix = Path(file_path).suffix.lower()

        if suffix == ".docx":
            return self._parse_docx(file_path)

        if suffix == ".xlsx":
            return self._parse_xlsx(file_path)

        raise ValueError(f"Unsupported office file: {suffix}")

    def _parse_docx(self, file_path: str) -> Document:
        doc = WordDocument(file_path)

        text = "\n".join(
            paragraph.text
            for paragraph in doc.paragraphs
            if paragraph.text.strip()
        )

        metadata = DocumentMetadata(
            source_type="docx",
            file_size=Path(file_path).stat().st_size,
        )

        return Document(
            id=str(uuid.uuid4()),
            name=Path(file_path).name,
            text=text,
            metadata=metadata,
        )

    def _parse_xlsx(self, file_path: str) -> Document:
        workbook = load_workbook(
            filename=file_path,
            data_only=True,
        )

        rows = []

        for sheet in workbook.worksheets:
            rows.append(f"=== Sheet: {sheet.title} ===")

            for row in sheet.iter_rows(values_only=True):
                values = [
                    str(value)
                    for value in row
                    if value is not None
                ]

                if values:
                    rows.append(" | ".join(values))

        metadata = DocumentMetadata(
            source_type="xlsx",
            file_size=Path(file_path).stat().st_size,
        )

        return Document(
            id=str(uuid.uuid4()),
            name=Path(file_path).name,
            text="\n".join(rows),
            metadata=metadata,
        )