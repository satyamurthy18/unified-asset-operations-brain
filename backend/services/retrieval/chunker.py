import re
import uuid

from models.document import Document, DocumentChunk, ChunkMetadata


class DocumentChunker:
    """
    Creates semantically meaningful chunks from industrial documents.
    """

    def __init__(
        self,
        chunk_size: int = 400,
        overlap: int = 80,
    ):
        self.chunk_size = chunk_size
        self.overlap = overlap

    def chunk_document(self, document: Document) -> list[DocumentChunk]:
        lines = [
            line.strip()
            for line in document.text.splitlines()
            if line.strip()
        ]

        blocks = self._create_blocks(lines)

        chunks: list[DocumentChunk] = []

        current = ""
        current_section = "General"

        for block in blocks:

            if self._is_heading(block):
                current_section = block
                continue

            if len(current) + len(block) < self.chunk_size:
                current += "\n" + block
            else:

                chunks.append(
                    self._build_chunk(
                        document,
                        current.strip(),
                        current_section,
                    )
                )

                overlap_text = current[-self.overlap :] if self.overlap else ""

                current = overlap_text + "\n" + block

        if current.strip():
            chunks.append(
                self._build_chunk(
                    document,
                    current.strip(),
                    current_section,
                )
            )

        return chunks

    def _create_blocks(self, lines: list[str]) -> list[str]:

        blocks = []

        buffer = []

        for line in lines:

            if self._is_list_item(line):

                if buffer:
                    blocks.append("\n".join(buffer))
                    buffer = []

                blocks.append(line)

            else:
                buffer.append(line)

        if buffer:
            blocks.append("\n".join(buffer))

        return blocks

    @staticmethod
    def _is_heading(text: str) -> bool:

        if len(text) > 80:
            return False

        if text.isupper():
            return True

        if text.endswith(":"):
            return True

        if re.match(r"^\d+(\.\d+)*\s+", text):
            return True

        return False

    @staticmethod
    def _is_list_item(text: str) -> bool:

        return bool(
            re.match(
                r"^(\d+\.|-|\*|•)",
                text,
            )
        )

    @staticmethod
    def _estimate_tokens(text: str) -> int:

        return max(1, len(text.split()))

    def _build_chunk(
        self,
        document: Document,
        text: str,
        section: str,
    ) -> DocumentChunk:

        return DocumentChunk(
            id=str(uuid.uuid4()),
            document_id=document.id,
            document_name=document.name,
            text=text,
            token_count=self._estimate_tokens(text),
            metadata=ChunkMetadata(
                section=section,
            ),
        )