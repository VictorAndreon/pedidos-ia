# pedidos-ia

API que recebe um pedido de compra em texto livre e devolve os itens estruturados,
usando um LLM (Gemini) para a extração.

```
"2 leite integral, meia dúzia de ovo e 500g de queijo"
        ↓
[{"nome": "leite integral", "quantidade": 2, "unidade": "un"},
 {"nome": "ovo",            "quantidade": 6, "unidade": "un"},
 {"nome": "queijo",         "quantidade": 500, "unidade": "g"}]
```

> Em desenvolvimento. Próximos passos: casar os itens com um catálogo real de
> produtos (PostgreSQL + pgvector), testes automatizados e deploy na AWS.

## Stack

Python 3.15 · FastAPI · Pydantic · pydantic-settings · Google Gen AI SDK · uv · Ruff · Docker

## Como rodar

Pré-requisitos: [uv](https://docs.astral.sh/uv/getting-started/), uma chave da
API do Gemini (gratuita no [Google AI Studio](https://aistudio.google.com/)) e Docker.

```bash
git clone https://github.com/VictorAndreon/pedidos-ia.git
cd pedidos-ia
uv sync
cp .env.example .env
```

### Subir o banco e carregar os produtos

```bash
docker compose up -d
uv run alembic upgrade head
uv run python scripts/carregar_catalogo.py
```

### Gerar embeddings

ps: No plano gratuito do Gemini são 1.000 embeddings por dia. Rode de novo nos dias seguintes até completar os 5.000.

```bash
uv run python scripts/gerar_embeddings.py
```

Preencha `GEMINI_API_KEY` e `GEMINI_MODEL` no `.env` e suba o servidor:

```bash
uv run fastapi dev
```

A documentação interativa fica em http://127.0.0.1:8000/docs.

## Exemplo

```bash
curl -X POST http://127.0.0.1:8000/pedidos/extrair \
  -H "Content-Type: application/json" \
  -d '{"texto": "2 leites e um pão"}'
```

```json
{
  "itens": [
    { "nome": "leite", "quantidade": 2.0, "unidade": "un" },
    { "nome": "pão", "quantidade": 1.0, "unidade": "un" }
  ]
}
```

| Situação                                | Resposta                |
| --------------------------------------- | ----------------------- |
| Pedido extraído                         | `200` com os itens      |
| Texto que não é pedido                  | `200` com `"itens": []` |
| Texto vazio ou acima de 1000 caracteres | `422`                   |
| Falha ou resposta inválida do LLM       | `502`                   |

## Estrutura

```
src/pedidos_ia/
├── main.py      # monta o app, registra handlers e routers
├── api/         # rotas
├── core/        # configuração e exceções
├── models/      # modelos Pydantic
└── services/    # regras de negócio (extrator com LLM)
```

## Desenvolvimento

```bash
uv run ruff check --fix && uv run ruff format
```

## Dados

Catálogo derivado do [Open Food Facts](https://world.openfoodfacts.org),
sob a licença [ODbL](https://opendatacommons.org/licenses/odbl/1-0/).
