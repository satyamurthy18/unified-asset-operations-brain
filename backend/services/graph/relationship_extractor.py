from typing import Dict, List

import spacy


class RelationshipExtractor:
    """
    Extracts relationships between named entities using dependency parsing.
    """

    def __init__(self):
        self.nlp = spacy.load("en_core_web_sm")

    def extract(self, text: str) -> List[Dict]:
        doc = self.nlp(text)

        relationships = []

        for sentence in doc.sents:
            entities = [ent for ent in sentence.ents]

            if len(entities) < 2:
                continue

            for i in range(len(entities) - 1):
                source = entities[i]
                target = entities[i + 1]

                relation = self._find_relation(sentence, source, target)

                relationships.append(
                    {
                        "source": source.text,
                        "source_label": source.label_,
                        "target": target.text,
                        "target_label": target.label_,
                        "relation": relation,
                    }
                )

        return relationships

    def _find_relation(self, sentence, source, target) -> str:
        for token in sentence:
            if token.pos_ == "VERB":
                return token.lemma_

        return "related_to"