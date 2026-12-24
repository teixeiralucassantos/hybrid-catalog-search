"""Indice invertido classico: termo -> lista de postagens (doc_id, frequencia
do termo naquele documento) -- a estrutura de dados por tras de qualquer
motor de busca textual, de Elasticsearch a Lucene.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

_TOKEN_RE = re.compile(r"[a-z0-9áéíóúâêôãõç]+")


def tokenize(text: str) -> list[str]:
    return _TOKEN_RE.findall(text.lower())


@dataclass
class Document:
    doc_id: str
    text: str
    attributes: dict
    term_frequencies: dict[str, int] = field(default_factory=dict)
    length: int = 0


class InvertedIndex:
    def __init__(self) -> None:
        self.documents: dict[str, Document] = {}
        self.postings: dict[str, dict[str, int]] = {}

    def add_document(self, doc_id: str, text: str, attributes: dict | None = None) -> None:
        tokens = tokenize(text)
        term_frequencies: dict[str, int] = {}
        for token in tokens:
            term_frequencies[token] = term_frequencies.get(token, 0) + 1

        self.documents[doc_id] = Document(
            doc_id=doc_id, text=text, attributes=attributes or {},
            term_frequencies=term_frequencies, length=len(tokens),
        )
        for term, freq in term_frequencies.items():
            self.postings.setdefault(term, {})[doc_id] = freq

    @property
    def vocabulary(self) -> set[str]:
        return set(self.postings.keys())

    @property
    def document_count(self) -> int:
        return len(self.documents)

    @property
    def average_document_length(self) -> float:
        if not self.documents:
            return 0.0
        return sum(d.length for d in self.documents.values()) / len(self.documents)

    def document_frequency(self, term: str) -> int:
        return len(self.postings.get(term, {}))

    def candidate_doc_ids(self, terms: list[str]) -> set[str]:
        """Documentos que contem pelo menos um dos termos (OR, nao AND)."""
        candidates: set[str] = set()
        for term in terms:
            candidates.update(self.postings.get(term, {}).keys())
        return candidates
