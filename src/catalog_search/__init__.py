"""Motor de busca de catalogo: indice invertido, BM25, tolerancia a erros
de digitacao, filtros de faceta e fusao de ranking.
"""

from .facets import AttributeEqualsFilter, CategoryFilter, PriceRangeFilter
from .fuzzy import correct_term, levenshtein_distance
from .index import InvertedIndex
from .scoring import bm25_score, fused_score, recency_boost
from .search_engine import CatalogSearchEngine, SearchHit

__all__ = [
    "AttributeEqualsFilter", "CategoryFilter", "PriceRangeFilter",
    "correct_term", "levenshtein_distance",
    "InvertedIndex",
    "bm25_score", "fused_score", "recency_boost",
    "CatalogSearchEngine", "SearchHit",
]
