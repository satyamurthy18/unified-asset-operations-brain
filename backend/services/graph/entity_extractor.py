from typing import Dict, List

import spacy


class EntityExtractor:
    """
    Extracts named entities from document text using spaCy.
    """

    def __init__(self):
        self.nlp = spacy.load("en_core_web_sm")

    def extract(self, text: str) -> List[Dict]:
        doc = self.nlp(text)

        entities = []

        for entity in doc.ents:
            entities.append(
                {
                    "text": entity.text,
                    "label": entity.label_,
                    "start": entity.start_char,
                    "end": entity.end_char,
                }
            )

        return entities