# Unified Asset & Operations Brain

A working prototype for the *AI for Industrial Knowledge Intelligence* challenge.
Ingests **arbitrary** documents (PDF, DOCX, XLSX/CSV, images, TXT/MD — scanned or
digital), extracts entities, builds a knowledge graph, and answers questions
through a RAG copilot with citations and confidence scores. Nothing is
hardcoded — the knowledge base is built entirely from whatever you upload.

## Architecture

```
kip/
├── backend/
│   ├── main.py         FastAPI app: upload / documents / graph / ask endpoints
│   ├── extraction.py   Real parsing: pdfplumber+OCR fallback, python-docx,
│   │                   pandas (xlsx/csv), pytesseract (images)
│   ├── entities.py     Generalized regex entity extraction + KG builder
│   ├── retrieval.py    TF-IDF (scikit-learn) chunk retrieval for the copilot
│   ├── copilot.py       Claude API call -> structured {answer, citations, confidence}
│   └── storage.py      JSON-file persistence (swap for a real DB if needed)
├── frontend/
│   └── index.html      Single-page UI (upload, corpus browser, KG view, chat)
├── data/                documents.json lives here after you ingest something
├── requirements.txt
└── .env.example
```

**Pipeline:** upload → `extraction.py` gets clean text out of any file
(OCR kicks in automatically if a PDF/image turns out to be a scan) →
`entities.py` extracts equipment/asset codes, regulatory & standards
references, personnel, dates, emails, and monetary values, and links them
into a knowledge graph → `retrieval.py` chunks every document into sentences
and finds the most relevant ones for a question → `copilot.py` asks Claude
to answer using *only* those excerpts, with per-claim citations.

## Setup

**1. System dependencies** (for OCR + PDF-to-image conversion):
```bash
# Debian/Ubuntu
sudo apt-get install tesseract-ocr poppler-utils

# macOS
brew install tesseract poppler
```

**2. Python dependencies:**
```bash
cd kip
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
```

**3. API key:**
```bash
cp .env.example .env
# edit .env and paste your ANTHROPIC_API_KEY
```

**4. Run:**
```bash
uvicorn backend.main:app --reload --port 8000
```
Open **http://localhost:8000** — the backend serves the frontend directly.

## API reference

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/api/ingest` | Upload one or more files (multipart `files[]`) |
| `GET` | `/api/documents` | List ingested documents + corpus stats |
| `GET` | `/api/documents/{id}` | Full text + extracted entities for one doc |
| `DELETE` | `/api/documents/{id}` | Remove one document |
| `DELETE` | `/api/documents` | Clear the whole knowledge base |
| `GET` | `/api/graph` | Knowledge graph nodes + edges |
| `POST` | `/api/ask` | `{"query": "..."}` → RAG answer with citations |

## What's real vs. what's a known limitation

**Real and working:**
- Server-side text extraction for PDF (native + OCR fallback), DOCX, XLSX/XLS/CSV, images, TXT/MD
- Entity extraction generalizes across domains (not hardcoded to any one industry) — equipment-style codes, regulatory/standard references, personnel, dates, emails, monetary amounts
- Knowledge graph is rebuilt from whatever's actually ingested
- Retrieval uses real TF-IDF cosine similarity, not string matching
- Persistence survives server restarts (`data/documents.json`)

**Known limitations to flag honestly (things a judge would ask about):**
- Retrieval is TF-IDF, not embeddings — good for a prototype, but a production
  system should move to a real vector store (e.g. pgvector, Chroma, Pinecone)
  for semantic (not just keyword-overlap) matching.
- `storage.py` is a single JSON file — fine for a demo/single user, not for
  concurrent multi-user production use. Swap in Postgres/SQLite for that.
- Entity extraction is regex-based. It generalizes well to codes/dates/emails/
  money, but true named-entity recognition (e.g. a spaCy or LLM-based NER
  pass) would catch things regex can't, like free-form equipment names or
  organization names without a fixed pattern.
- OCR quality depends on scan quality; no image pre-processing (deskew,
  binarization) is applied yet.
- No authentication — add it before deploying anywhere multi-tenant.

## Mapping to the challenge brief

| Brief ask | Where it lives |
|---|---|
| Universal Document Ingestion & Knowledge Graph Agent | `extraction.py` + `entities.py` |
| Expert Knowledge Copilot (RAG, citations, confidence) | `retrieval.py` + `copilot.py` |
| OCR & Document Intelligence | `extraction.py` (`_ocr_pdf`, `_extract_image`) |
| Knowledge Graphs & Industrial Ontology Engineering | `entities.py` (`build_knowledge_graph`) |

Not yet built from the brief's other suggested areas: **Maintenance
Intelligence & RCA Agent**, and **Quality & Regulatory Compliance
Intelligence** as standalone agents — both are natural next additions on top
of this ingestion + KG + copilot foundation.
