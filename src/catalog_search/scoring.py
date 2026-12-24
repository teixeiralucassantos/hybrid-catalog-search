"""Scoring: relevancia lexica via BM25 Okapi, e fusao de ranking que
combina relevancia textual com sinais de negocio (popularidade,
recencia) -- a parte que diferencia busca de catalogo de busca de
documentos genericos.
"""
from __future__ import annotations

import math
from datetime import datetime

from .index import InvertedIndex, tokenize

_K1 = 1.5
_B = 0.75


def bm25_score(index: InvertedIndex, doc_id: str, query_terms: list[str]) -> float:
    document = index.documents[doc_id]
    avg_length = index.average_document_length or 1.0
    score = 0.0
    for term in query_terms:
        term_freq = document.term_frequencies.get(term, 0)
        if term_freq == 0:
            continue
        doc_freq = index.document_frequency(term)
        idf = math.log(1 + (index.document_count - doc_freq + 0.5) / (doc_freq + 0.5))
        numerator = term_freq * (_K1 + 1)
        denominator = term_freq + _K1 * (1 - _B + _B * document.length / avg_length)
        score += idf * (numerator / denominator)
    return score


def recency_boost(added_at: datetime, as_of: datetime, half_life_days: float = 90.0) -> float:
    """Decaimento exponencial: 1.0 para um item recem-adicionado, caindo pela
    metade a cada `half_life_days` dias de idade.
    """
    age_days = max((as_of - added_at).days, 0)
    return 0.5 ** (age_days / half_life_days)


def fused_score(
    bm25: float,
    popularity: float,
    recency: float,
    bm25_weight: float = 1.0,
    popularity_weight: float = 0.3,
    recency_weight: float = 0.2,
) -> float:
    """Combinacao linear ponderada -- o padrao mais simples e mais usado de
    fusao de ranking (bem mais barato que aprender um modelo de ranking).
    """
    return bm25_weight * bm25 + popularity_weight * popularity + recency_weight * recency


def tokenize_query(query: str) -> list[str]:
    return tokenize(query)
