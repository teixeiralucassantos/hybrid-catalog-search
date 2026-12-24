from catalog_search.fuzzy import correct_term, levenshtein_distance


def test_levenshtein_distance_known_values():
    assert levenshtein_distance("notebok", "notebook") == 1
    assert levenshtein_distance("gato", "gato") == 0


def test_correct_term_returns_same_term_when_already_in_vocabulary():
    assert correct_term("notebook", {"notebook", "mouse"}, max_distance=1) == "notebook"


def test_correct_term_fixes_typo_within_max_distance():
    assert correct_term("notebok", {"notebook", "mouse"}, max_distance=1) == "notebook"


def test_correct_term_leaves_term_unchanged_when_too_far_from_vocabulary():
    assert correct_term("xpto123", {"notebook", "mouse"}, max_distance=1) == "xpto123"


def test_correct_term_prunes_by_length_difference():
    # "a" esta a mais de max_distance de "notebook" so por diferenca de tamanho;
    # a poda nao deve fazer a funcao escolher um candidato errado.
    result = correct_term("a", {"notebook"}, max_distance=1)
    assert result == "a"
