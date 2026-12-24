"""Motor de busca de catalogo: une indice invertido, correcao fuzzy de
termos, filtros de faceta e fusao de ranking num unico `search()`.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from .facets import Filter, apply_filters
from .fuzzy import correct_term
from .index import Document, InvertedIndex
from .scoring import bm25_score, fused_score, recency_boost, tokenize_query


@dataclass(frozen=True)
class SearchHit:
    doc_id: str
    score: float
    document: Document


class CatalogSearchEngine:
    def __init__(self, index: InvertedIndex | None = None):
        self.index = index or InvertedIndex()

    def index_product(self, doc_id: str, text: str, attributes: dict) -> None:
        self.index.add_document(doc_id, text, attributes)

    def search(
        self,
        query: str,
        filters: list[Filter] | None = None,
        top_k: int = 10,
        as_of: datetime | None = None,
        fuzzy_max_distance: int = 1,
    ) -> list[SearchHit]:
        as_of = as_of or datetime.now()
        vocabulary = self.index.vocabulary
        raw_terms = tokenize_query(query)
        corrected_terms = [correct_term(t, vocabulary, fuzzy_max_distance) for t in raw_terms]

        candidate_ids = self.index.candidate_doc_ids(corrected_terms)
        if filters:
            candidate_docs = [self.index.documents[doc_id] for doc_id in candidate_ids]
            candidate_docs = apply_filters(candidate_docs, filters)
            candidate_ids = {doc.doc_id for doc in candidate_docs}

        hits = []
        for doc_id in candidate_ids:
            document = self.index.documents[doc_id]
            bm25 = bm25_score(self.index, doc_id, corrected_terms)
            popularity = float(document.attributes.get("popularity", 0.0))
            added_at = document.attributes.get("added_at")
            recency = recency_boost(added_at, as_of) if added_at else 0.0
            score = fused_score(bm25, popularity, recency)
            hits.append(SearchHit(doc_id, score, document))

        hits.sort(key=lambda h: h.score, reverse=True)
        return hits[:top_k]
