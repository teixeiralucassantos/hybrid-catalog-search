from datetime import datetime

from catalog_search.facets import CategoryFilter, PriceRangeFilter
from catalog_search.search_engine import CatalogSearchEngine


def _engine():
    engine = CatalogSearchEngine()
    engine.index_product("p1", "notebook dell gamer 16gb ram", {
        "category": "eletronicos", "price": 4500.0, "popularity": 10.0, "added_at": datetime(2024, 1, 1),
    })
    engine.index_product("p2", "notebook hp escritorio 8gb ram", {
        "category": "eletronicos", "price": 2500.0, "popularity": 50.0, "added_at": datetime(2024, 1, 1),
    })
    engine.index_product("p3", "mesa de escritorio de madeira", {
        "category": "moveis", "price": 800.0, "popularity": 5.0, "added_at": datetime(2024, 1, 1),
    })
    return engine


def test_search_returns_relevant_documents_only():
    engine = _engine()
    hits = engine.search("notebook", as_of=datetime(2024, 1, 2))
    assert {h.doc_id for h in hits} == {"p1", "p2"}


def test_search_tolerates_typos():
    engine = _engine()
    hits = engine.search("notebok", as_of=datetime(2024, 1, 2))  # erro de digitacao
    assert {h.doc_id for h in hits} == {"p1", "p2"}


def test_search_applies_category_filter():
    engine = _engine()
    hits = engine.search("notebook", filters=[CategoryFilter(["moveis"])], as_of=datetime(2024, 1, 2))
    assert hits == []


def test_search_applies_price_range_filter():
    engine = _engine()
    hits = engine.search("notebook", filters=[PriceRangeFilter(0, 3000)], as_of=datetime(2024, 1, 2))
    assert {h.doc_id for h in hits} == {"p2"}


def test_search_respects_top_k():
    engine = _engine()
    hits = engine.search("notebook", top_k=1, as_of=datetime(2024, 1, 2))
    assert len(hits) == 1


def test_search_ranks_higher_popularity_above_lower_when_bm25_similar():
    engine = _engine()
    hits = engine.search("notebook", as_of=datetime(2024, 1, 2))
    # p2 (popularidade 50) deve vir antes de p1 (popularidade 10), pois tem
    # bm25 semelhante mas muito mais popularidade.
    doc_ids_in_order = [h.doc_id for h in hits]
    assert doc_ids_in_order[0] == "p2"
