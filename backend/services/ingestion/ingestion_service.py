from pathlib import Path

from models.document import Document
from services.ingestion.image_parser import ImageParser
from services.ingestion.office_parser import OfficeParser
from services.ingestion.pdf_parser import PDFParser
from services.ingestion.metadata import MetadataExtractor


class IngestionService:
    """
    Routes files to the appropriate parser and enriches them with metadata.
    """

    def __init__(self):
        self.pdf_parser = PDFParser()
        self.office_parser = OfficeParser()
        self.image_parser = ImageParser()

    def ingest(self, file_path: str) -> Document:
        suffix = Path(file_path).suffix.lower()

        if suffix == ".pdf":
            document = self.pdf_parser.parse(file_path)

        elif suffix in {".docx", ".xlsx"}:
            document = self.office_parser.parse(file_path)

        elif suffix in {
            ".png",
            ".jpg",
            ".jpeg",
            ".bmp",
            ".tif",
            ".tiff",
        }:
            document = self.image_parser.parse(file_path)

        else:
            raise ValueError(f"Unsupported file type: {suffix}")

        metadata = MetadataExtractor.extract(file_path)

        document.metadata.file_size = metadata["file_size"]
        document.metadata.source_type = metadata["extension"].replace(".", "")

        if hasattr(document.metadata, "extra"):
            document.metadata.extra.update(metadata)

        return document