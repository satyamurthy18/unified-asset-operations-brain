"""Central knowledge base: persistence, retrieval, graph, and stats."""

from __future__ import annotations

import json
import re
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from core.compliance_engine import analyze_compliance
from core.industrial_extractor import (
    build_document_graph,
    extract_entities,
    merge_graphs,
)

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
STORE_PATH = DATA_DIR / "knowledge_base.json"
UPLOAD_DIR = DATA_DIR / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


class KnowledgeBase:
    def __init__(self) -> None:
        self.documents: dict[str, dict[str, Any]] = {}
        self.chunks: list[dict[str, Any]] = []
        self.graph: dict[str, list] = {"nodes": [], "edges": []}
        self.query_count = 0
        self._vectorizer: TfidfVectorizer | None = None
        self._matrix = None
        self._load()

    def _load(self) -> None:
        if not STORE_PATH.exists():
            return
        try:
            data = json.loads(STORE_PATH.read_text(encoding="utf-8"))
            self.documents = data.get("documents", {})
            self.chunks = data.get("chunks", [])
            self.graph = data.get("graph", {"nodes": [], "edges": []})
            self.query_count = data.get("query_count", 0)
            self._rebuild_index()
        except (json.JSONDecodeError, OSError):
            pass

    def _save(self) -> None:
        payload = {
            "documents": self.documents,
            "chunks": self.chunks,
            "graph": self.graph,
            "query_count": self.query_count,
        }
        STORE_PATH.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")

    def _rebuild_index(self) -> None:
        if not self.chunks:
            self._vectorizer = None
            self._matrix = None
            return
        texts = [c["text"] for c in self.chunks]
        self._vectorizer = TfidfVectorizer(
            stop_words="english",
            max_features=8000,
            ngram_range=(1, 2),
        )
        self._matrix = self._vectorizer.fit_transform(texts)

    def _chunk_text(self, text: str, doc_id: str, doc_name: str) -> list[dict]:
        sentences = re.split(r"(?<=[.!?])\s+|\n+", text)
        chunks: list[dict] = []
        buffer = ""
        chunk_size = 400

        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
            if len(buffer) + len(sentence) < chunk_size:
                buffer = f"{buffer} {sentence}".strip()
            else:
                if buffer:
                    chunks.append(self._make_chunk(buffer, doc_id, doc_name))
                buffer = sentence
        if buffer:
            chunks.append(self._make_chunk(buffer, doc_id, doc_name))
        return chunks

    @staticmethod
    def _make_chunk(text: str, doc_id: str, doc_name: str) -> dict:
        return {
            "id": str(uuid.uuid4()),
            "document_id": doc_id,
            "document_name": doc_name,
            "text": text,
            "source": doc_name,
            "excerpt": text[:200],
        }

    def ingest_text(
        self,
        name: str,
        text: str,
        ext: str = ".txt",
        source_path: str | None = None,
    ) -> dict[str, Any]:
        doc_id = str(uuid.uuid4())
        word_count = len(text.split())
        entities = extract_entities(text)
        doc_graph = build_document_graph(doc_id, name, text)

        record = {
            "id": doc_id,
            "name": name,
            "ext": ext.lstrip(".").upper() or "TXT",
            "text": text,
            "word_count": word_count,
            "entities": entities,
            "ingested_at": datetime.now(timezone.utc).isoformat(),
            "source_path": source_path,
        }
        self.documents[doc_id] = record
        new_chunks = self._chunk_text(text, doc_id, name)
        self.chunks = [c for c in self.chunks if c["document_id"] != doc_id]
        self.chunks.extend(new_chunks)

        graphs = [build_document_graph(d["id"], d["name"], d["text"]) for d in self.documents.values()]
        self.graph = merge_graphs(graphs)

        self._rebuild_index()
        self._save()

        return {
            "id": doc_id,
            "name": name,
            "entities_found": len(entities),
            "chunks_indexed": len(new_chunks),
            "graph_nodes": len(doc_graph["nodes"]),
            "graph_edges": len(doc_graph["edges"]),
        }

    def ingest_file(self, filename: str, content: bytes) -> dict[str, Any]:
        safe_name = Path(filename).name
        ext = Path(safe_name).suffix.lower()
        dest = UPLOAD_DIR / f"{uuid.uuid4()}_{safe_name}"
        dest.write_bytes(content)

        text = self._extract_text(str(dest), ext)
        if not text.strip():
            raise ValueError(f"Could not extract text from {safe_name}")

        return self.ingest_text(safe_name, text, ext=ext, source_path=str(dest))

    def _extract_text(self, path: str, ext: str) -> str:
        if ext in {".txt", ".md", ".csv"}:
            return Path(path).read_text(encoding="utf-8", errors="ignore")

        if ext == ".pdf":
            import fitz

            doc = fitz.open(path)
            parts = [page.get_text("text") for page in doc if page.get_text("text")]
            doc.close()
            return "\n".join(parts)

        if ext == ".docx":
            from docx import Document as WordDocument

            doc = WordDocument(path)
            return "\n".join(p.text for p in doc.paragraphs if p.text.strip())

        if ext in {".xlsx", ".xls"}:
            from openpyxl import load_workbook

            wb = load_workbook(path, data_only=True)
            rows = []
            for sheet in wb.worksheets:
                rows.append(f"=== Sheet: {sheet.title} ===")
                for row in sheet.iter_rows(values_only=True):
                    vals = [str(v) for v in row if v is not None]
                    if vals:
                        rows.append(" | ".join(vals))
            return "\n".join(rows)

        if ext in {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff"}:
            try:
                import pytesseract
                from PIL import Image

                return pytesseract.image_to_string(Image.open(path))
            except Exception:
                return ""

        raise ValueError(f"Unsupported file type: {ext}")

    def search(self, query: str, top_k: int = 5) -> list[dict[str, Any]]:
        if not self.chunks or self._matrix is None or self._vectorizer is None:
            return []

        q_vec = self._vectorizer.transform([query])
        scores = cosine_similarity(q_vec, self._matrix).flatten()
        ranked = sorted(
            zip(self.chunks, scores),
            key=lambda x: x[1],
            reverse=True,
        )[:top_k]

        results = []
        for chunk, score in ranked:
            if score <= 0:
                continue
            results.append({**chunk, "score": float(score)})
        return results

    def get_corpus_text(self) -> str:
        return "\n\n".join(d["text"] for d in self.documents.values())

    def get_stats(self) -> dict[str, Any]:
        entity_count = sum(len(d.get("entities", [])) for d in self.documents.values())
        file_types = len({d.get("ext", "?") for d in self.documents.values()}) or 0
        return {
            "documents": len(self.documents),
            "chunks": len(self.chunks),
            "entities": entity_count,
            "edges": len(self.graph.get("edges", [])),
            "nodes": len(self.graph.get("nodes", [])),
            "queries": self.query_count,
            "file_types": file_types or "—",
        }

    def list_documents(self) -> list[dict]:
        return [
            {
                "id": d["id"],
                "name": d["name"],
                "ext": d.get("ext", "TXT"),
                "ingested_at": d.get("ingested_at"),
                "word_count": d.get("word_count", 0),
            }
            for d in self.documents.values()
        ]

    def get_document(self, doc_id: str) -> dict | None:
        return self.documents.get(doc_id)

    def delete_document(self, doc_id: str) -> None:
        if doc_id not in self.documents:
            raise KeyError(doc_id)
        del self.documents[doc_id]
        self.chunks = [c for c in self.chunks if c["document_id"] != doc_id]
        graphs = [
            build_document_graph(d["id"], d["name"], d["text"])
            for d in self.documents.values()
        ]
        self.graph = merge_graphs(graphs) if graphs else {"nodes": [], "edges": []}
        self._rebuild_index()
        self._save()

    def clear(self) -> None:
        self.documents.clear()
        self.chunks.clear()
        self.graph = {"nodes": [], "edges": []}
        self._rebuild_index()
        self._save()

    def record_query(self) -> None:
        self.query_count += 1
        self._save()

    def compliance_report(self) -> dict:
        names = [d["name"] for d in self.documents.values()]
        return analyze_compliance(self.get_corpus_text(), names)

    def seed_demo(self) -> dict:
        samples_dir = DATA_DIR / "samples"
        ingested = []
        if samples_dir.exists():
            for path in sorted(samples_dir.glob("*.txt")):
                text = path.read_text(encoding="utf-8")
                result = self.ingest_text(path.name, text, ext=".txt")
                ingested.append(result)
        return {"ingested": len(ingested), "documents": ingested}


kb = KnowledgeBase()
