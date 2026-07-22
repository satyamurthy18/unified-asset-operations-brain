from services.ingestion.ingestion_service import IngestionService


class ExtractionService:
    def __init__(self):
        self.ingestion = IngestionService()

    def extract(self, file_path: str):
        return self.ingestion.ingest(file_path)