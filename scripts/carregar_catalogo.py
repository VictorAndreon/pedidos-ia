from pathlib import Path

from sqlalchemy.dialects.postgresql import insert

from pedidos_ia.core.db import get_engine
from pedidos_ia.models.produto import Produto, ProdutoCriar

ORIGEM = Path("data/catalogo_brasil.jsonl")


def main() -> None:
    with ORIGEM.open(encoding="utf-8") as arquivo:
        produtos = [
            ProdutoCriar.model_validate_json(linha).model_dump() for linha in arquivo
        ]

        print(f"{len(produtos)} produtos lidos de {ORIGEM}")
        comando = (
            insert(Produto)
            .values(produtos)
            .on_conflict_do_nothing(index_elements=["codigo"])
            .returning(Produto.id)
        )

        with get_engine().begin() as conexao:
            novos = conexao.execute(comando).all()

            print(f"{len(novos)} produtos novos gravados")


if __name__ == "__main__":
    main()
