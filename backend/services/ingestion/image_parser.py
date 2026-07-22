import uuid
from pathlib import Path

import pytesseract
from PIL import Image

from models.document import Document, DocumentMetadata
from services.ingestion.parser import DocumentParser


class ImageParser(DocumentParser):
    """
    Parser for image documents using OCR.
    Supports PNG, JPG, JPEG, BMP and TIFF.
    """

    SUPPORTED_FORMATS = {
        ".png",
        ".jpg",
        ".jpeg",
        ".bmp",
        ".tiff",
        ".tif",
    }

    def parse(self, file_path: str) -> Document:
        path = Path(file_path)

        if path.suffix.lower() not in self.SUPPORTED_FORMATS:
            raise ValueError(
                f"Unsupported image format: {path.suffix}"
            )

        image = Image.open(file_path)

        text = pytesseract.image_to_string(image)

        metadata = DocumentMetadata(
            source_type="image",
            file_size=path.stat().st_size,
            page_count=1,
        )

        return Document(
            id=str(uuid.uuid4()),
            name=path.name,
            text=text.strip(),
            metadata=metadata,
        )