from datetime import datetime
from pathlib import Path
from typing import Dict, Any


class MetadataExtractor:
    """
    Extracts common metadata from a document.
    """

    @staticmethod
    def extract(file_path: str) -> Dict[str, Any]:
        path = Path(file_path)
        stat = path.stat()

        return {
            "filename": path.name,
            "extension": path.suffix.lower(),
            "file_size": stat.st_size,
            "created_at": datetime.fromtimestamp(stat.st_ctime).isoformat(),
            "modified_at": datetime.fromtimestamp(stat.st_mtime).isoformat(),
        }

    @staticmethod
    def enrich(metadata: Dict[str, Any], **kwargs) -> Dict[str, Any]:
        metadata.update(kwargs)
        return metadata