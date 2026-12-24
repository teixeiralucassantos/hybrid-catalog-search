from catalog_search.facets import AttributeEqualsFilter, CategoryFilter, PriceRangeFilter, apply_filters
from catalog_search.index import Document


def _doc(doc_id, **attrs):
    return Document(doc_id=doc_id, text="", attributes=attrs)


def test_category_filter():
    docs = [_doc("p1", category="eletronicos"), _doc("p2", category="moveis")]
    result = apply_filters(docs, [CategoryFilter(["eletronicos"])])
    assert [d.doc_id for d in result] == ["p1"]


def test_price_range_filter():
    docs = [_doc("p1", price=100), _doc("p2", price=500), _doc("p3", price=None)]
    result = apply_filters(docs, [PriceRangeFilter(50, 200)])
    assert [d.doc_id for d in result] == ["p1"]


def test_attribute_equals_filter():
    docs = [_doc("p1", cor="azul"), _doc("p2", cor="vermelho")]
    result = apply_filters(docs, [AttributeEqualsFilter("cor", "azul")])
    assert [d.doc_id for d in result] == ["p1"]


def test_multiple_filters_are_combined_with_and():
    docs = [_doc("p1", category="eletronicos", price=100), _doc("p2", category="eletronicos", price=999)]
    result = apply_filters(docs, [CategoryFilter(["eletronicos"]), PriceRangeFilter(0, 200)])
    assert [d.doc_id for d in result] == ["p1"]
