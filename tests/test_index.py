from catalog_search.index import InvertedIndex, tokenize


def test_tokenize_lowercases_and_strips_punctuation():
    assert tokenize("Notebook Dell, 16GB RAM!") == ["notebook", "dell", "16gb", "ram"]


def test_add_document_builds_postings():
    index = InvertedIndex()
    index.add_document("p1", "notebook dell notebook gamer")
    assert index.postings["notebook"] == {"p1": 2}
    assert index.postings["dell"] == {"p1": 1}
    assert index.document_count == 1


def test_document_frequency_counts_distinct_documents():
    index = InvertedIndex()
    index.add_document("p1", "notebook dell")
    index.add_document("p2", "notebook hp")
    assert index.document_frequency("notebook") == 2
    assert index.document_frequency("dell") == 1


def test_candidate_doc_ids_is_union_not_intersection():
    index = InvertedIndex()
    index.add_document("p1", "notebook")
    index.add_document("p2", "mouse")
    assert index.candidate_doc_ids(["notebook", "mouse"]) == {"p1", "p2"}


def test_average_document_length():
    index = InvertedIndex()
    index.add_document("p1", "um dois tres")
    index.add_document("p2", "um")
    assert index.average_document_length == 2.0
