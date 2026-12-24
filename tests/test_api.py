from fastapi.testclient import TestClient

from catalog_search.api import app

client = TestClient(app)


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_index_and_search_product():
    client.post("/products", json={
        "doc_id": "p1", "text": "notebook dell gamer", "category": "eletronicos", "price": 4000.0, "popularity": 10.0,
    })
    response = client.post("/search", json={"query": "notebook"})
    assert response.status_code == 200
    results = response.json()
    assert any(r["doc_id"] == "p1" for r in results)


def test_search_with_price_filter_excludes_out_of_range_product():
    client.post("/products", json={
        "doc_id": "p2", "text": "notebook premium", "category": "eletronicos", "price": 9000.0, "popularity": 1.0,
    })
    response = client.post("/search", json={"query": "notebook", "min_price": 0, "max_price": 1000})
    results = response.json()
    assert all(r["doc_id"] != "p2" for r in results)
