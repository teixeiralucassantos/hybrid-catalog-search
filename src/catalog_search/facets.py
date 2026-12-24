"""Filtros de faceta (categoria, faixa de preco, atributo exato) aplicados
como pos-filtro sobre o conjunto de documentos candidatos da busca
textual -- o padrao de busca faceted de e-commerce.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .index import Document


@dataclass(frozen=True)
class CategoryFilter:
    categories: list[str]

    def matches(self, document: Document) -> bool:
        return document.attributes.get("category") in self.categories


@dataclass(frozen=True)
class PriceRangeFilter:
    min_price: float
    max_price: float

    def matches(self, document: Document) -> bool:
        price = document.attributes.get("price")
        if price is None:
            return False
        return self.min_price <= price <= self.max_price


@dataclass(frozen=True)
class AttributeEqualsFilter:
    key: str
    value: Any

    def matches(self, document: Document) -> bool:
        return document.attributes.get(self.key) == self.value


Filter = CategoryFilter | PriceRangeFilter | AttributeEqualsFilter


def apply_filters(documents: list[Document], filters: list[Filter]) -> list[Document]:
    return [doc for doc in documents if all(f.matches(doc) for f in filters)]
