"""API REST (FastAPI) do motor de busca de catalogo."""
from __future__ import annotations

from datetime import datetime

from fastapi import FastAPI
from pydantic import BaseModel, Field

from .facets import CategoryFilter, PriceRangeFilter
from .search_engine import CatalogSearchEngine

app = FastAPI(title="Hybrid Catalog Search", version="1.0.0")
_engine = CatalogSearchEngine()


class ProductIn(BaseModel):
    doc_id: str
    text: str
    category: str | None = None
    price: float | None = None
    popularity: float = 0.0
    added_at: datetime | None = None


class SearchRequest(BaseModel):
    query: str
    categories: list[str] | None = None
    min_price: float | None = None
    max_price: float | None = None
    top_k: int = Field(default=10, ge=1, le=100)


@app.post("/products")
def index_product(payload: ProductIn) -> dict[str, str]:
    attributes = {
        "category": payload.category,
        "price": payload.price,
        "popularity": payload.popularity,
        "added_at": payload.added_at or datetime.now(),
    }
    _engine.index_product(payload.doc_id, payload.text, attributes)
    return {"status": "indexado"}


@app.post("/search")
def search(payload: SearchRequest) -> list[dict]:
    filters = []
    if payload.categories:
        filters.append(CategoryFilter(payload.categories))
    if payload.min_price is not None and payload.max_price is not None:
        filters.append(PriceRangeFilter(payload.min_price, payload.max_price))

    hits = _engine.search(payload.query, filters=filters or None, top_k=payload.top_k)
    return [
        {"doc_id": h.doc_id, "score": h.score, "text": h.document.text, "attributes": h.document.attributes}
        for h in hits
    ]


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
