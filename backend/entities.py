from services.graph.entity_extractor import EntityExtractor


class EntityService:
    def __init__(self):
        self.extractor = EntityExtractor()

    def extract(self, text: str):
        return self.extractor.extract(text)