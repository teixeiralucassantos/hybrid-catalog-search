"""Tolerancia a erros de digitacao: corrige um termo de busca ausente do
vocabulario para o termo mais proximo que de fato existe no indice,
dentro de uma distancia de edicao maxima.
"""
from __future__ import annotations


def levenshtein_distance(a: str, b: str) -> int:
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)
    previous_row = list(range(len(b) + 1))
    for i, char_a in enumerate(a, start=1):
        current_row = [i] + [0] * len(b)
        for j, char_b in enumerate(b, start=1):
            cost = 0 if char_a == char_b else 1
            current_row[j] = min(
                previous_row[j] + 1,
                current_row[j - 1] + 1,
                previous_row[j - 1] + cost,
            )
        previous_row = current_row
    return previous_row[len(b)]


def correct_term(term: str, vocabulary: set[str], max_distance: int = 1) -> str:
    """Devolve o proprio termo se ja esta no vocabulario; senao, o termo do
    vocabulario mais proximo dentro de `max_distance`; senao, o termo original
    sem correcao (melhor buscar por ele do que descartar a busca).
    """
    if term in vocabulary:
        return term

    best_term = term
    best_distance = max_distance + 1
    for candidate in vocabulary:
        # poda barata: palavras com tamanho muito diferente nao podem estar
        # dentro da distancia maxima.
        if abs(len(candidate) - len(term)) > max_distance:
            continue
        distance = levenshtein_distance(term, candidate)
        if distance < best_distance:
            best_distance = distance
            best_term = candidate

    return best_term if best_distance <= max_distance else term
