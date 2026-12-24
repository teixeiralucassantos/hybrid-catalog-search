# Hybrid Catalog Search

Motor de busca de catálogo (e-commerce) combinando **índice invertido
com BM25**, **tolerância a erros de digitação**, **filtros de faceta**
(categoria, faixa de preço, atributo exato) e **fusão de ranking** que
mistura relevância textual com sinais de negócio (popularidade,
recência) — o conjunto de técnicas por trás de qualquer busca de
catálogo de produtos de verdade, implementado do zero sem Elasticsearch
nem nenhum serviço pago.

## Problema resolvido

Busca textual pura (só relevância do texto) ignora o que realmente
importa num catálogo: um produto popular deveria aparecer antes de um
obscuro com relevância textual igual; um erro de digitação do usuário
não deveria zerar os resultados; e o usuário quer refinar por preço e
categoria. Este projeto implementa as três coisas juntas, com cada peça
testável isoladamente.

## Funcionalidades

- **Índice invertido** (`index.py`): estrutura clássica termo → lista de
  postagens, com frequência de termo por documento e tamanho médio de
  documento, a base para o BM25.
- **BM25 Okapi** (`scoring.py`): relevância textual calculada a partir
  do índice invertido.
- **Tolerância a erros de digitação** (`fuzzy.py`): termos de busca
  ausentes do vocabulário são corrigidos para o termo mais próximo do
  índice via distância de edição, dentro de um limite configurável.
- **Filtros de faceta** (`facets.py`): categoria, faixa de preço,
  atributo exato — aplicados como pós-filtro sobre os candidatos da
  busca textual.
- **Fusão de ranking** (`scoring.py`): combinação ponderada de BM25 +
  popularidade + decaimento de recência (meia-vida configurável).
- **API REST** (`api.py`): indexação de produtos e busca com filtros.

## Arquitetura

```
src/catalog_search/
├── index.py          # indice invertido (termo -> postagens)
├── fuzzy.py             # correcao de termos por distancia de edicao
├── scoring.py              # BM25 + fusao de ranking (popularidade/recencia)
├── facets.py                  # filtros de categoria/preco/atributo
├── search_engine.py              # une tudo em um unico search()
└── api.py                           # API REST (FastAPI)
```

## Pré-requisitos

- Python 3.11+
- (opcional) Docker e Docker Compose

## Instalação

```bash
pip install -r requirements.txt
```

## Execução

```bash
uvicorn catalog_search.api:app --app-dir src --reload --port 8005
```

Ou com Docker: `docker compose up --build`.

## Exemplo de uso

```bash
curl -X POST http://localhost:8005/products -H "Content-Type: application/json" -d '{
  "doc_id": "p1", "text": "notebook dell gamer 16gb ram",
  "category": "eletronicos", "price": 4500.0, "popularity": 10.0
}'

curl -X POST http://localhost:8005/search -H "Content-Type: application/json" -d '{
  "query": "notebok",
  "min_price": 0, "max_price": 5000
}'
```

A busca por "notebok" (com erro de digitação) ainda encontra "notebook",
graças à correção por distância de edição.

## Endpoints

| Método | Rota | Descrição |
|---|---|---|
| POST | `/products` | Indexa um produto |
| POST | `/search` | Busca com filtros de categoria/preço |
| GET | `/health` | Verificação de disponibilidade |

## Testes

```bash
pytest
```

Os testes cobrem o índice invertido (postagens, frequência de
documento, união de candidatos), a correção fuzzy com casos conhecidos
de distância de edição (incluindo o caso em que nenhum termo está perto
o suficiente), o BM25 verificado por comparação relativa (documento com
mais ocorrências pontua mais alto; termo mais raro pontua mais alto por
IDF), o decaimento de recência com meia-vida exata, os filtros de
faceta isolados e combinados, e o motor de busca de ponta a ponta —
incluindo o teste de que popularidade realmente reordena resultados com
relevância textual parecida.

## Limitações conhecidas

- A correção fuzzy é O(vocabulário) por termo de busca — adequada para
  catálogos de até dezenas de milhares de termos distintos; um catálogo
  maior pediria uma estrutura como BK-tree.
- Busca é "OR" entre os termos (candidatos = união), com ranking
  decidindo a ordem; não há suporte a frases exatas entre aspas.

## Licença

MIT — ver [LICENSE](LICENSE).
