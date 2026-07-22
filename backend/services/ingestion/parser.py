from abc import ABC, abstractmethod

from models.document import Document


class DocumentParser(ABC):
    """
    Base interface for all document parsers.
    """

    @abstractmethod
    def parse(self, file_path: str) -> Document:
        """
        Parse a document and return a Document object.
        """
        raise NotImplementedError