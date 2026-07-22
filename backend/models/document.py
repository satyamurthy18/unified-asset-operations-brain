from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class DocumentMetadata(BaseModel):
    author: str | None = None
    created_at: datetime | None = None
    modified_at: datetime | None = None
    page_count: int | None = None
    language: str | None = None
    source_type: str | None = None
    file_size: int | None = None


class Document(BaseModel):
    id: str
    name: str
    text: str
    metadata: DocumentMetadata = Field(default_factory=DocumentMetadata)


class ChunkMetadata(BaseModel):
    page: int | None = None
    section: str | None = None
    heading: str | None = None
    entities: list[str] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)
    extra: dict[str, Any] = Field(default_factory=dict)


class DocumentChunk(BaseModel):
    id: str
    document_id: str
    document_name: str

    text: str

    token_count: int

    metadata: ChunkMetadata = Field(default_factory=ChunkMetadata)