from datetime import datetime, timedelta

from catalog_search.index import InvertedIndex
from catalog_search.scoring import bm25_score, fused_score, recency_boost


def test_bm25_score_is_zero_when_term_not_in_document():
    index = InvertedIndex()
    index.add_document("p1", "notebook dell")
    assert bm25_score(index, "p1", ["mouse"]) == 0.0


def test_bm25_score_favors_document_with_higher_term_frequency():
    index = InvertedIndex()
    index.add_document("p1", "notebook notebook notebook dell")
    index.add_document("p2", "notebook dell")
    score_p1 = bm25_score(index, "p1", ["notebook"])
    score_p2 = bm25_score(index, "p2", ["notebook"])
    assert score_p1 > score_p2


def test_bm25_score_rarer_term_scores_higher_due_to_idf():
    index = InvertedIndex()
    index.add_document("p1", "notebook comum")
    index.add_document("p2", "notebook comum")
    index.add_document("p3", "notebook raro")
    score_comum = bm25_score(index, "p1", ["comum"])
    score_raro = bm25_score(index, "p3", ["raro"])
    assert score_raro > score_comum


def test_recency_boost_decays_over_time():
    now = datetime(2024, 6, 1)
    fresh = recency_boost(now, now, half_life_days=90)
    old = recency_boost(now - timedelta(days=90), now, half_life_days=90)
    assert fresh == 1.0
    assert abs(old - 0.5) < 1e-9


def test_fused_score_combines_all_signals_with_weights():
    score = fused_score(bm25=1.0, popularity=1.0, recency=1.0, bm25_weight=1.0, popularity_weight=0.3, recency_weight=0.2)
    assert abs(score - 1.5) < 1e-9
