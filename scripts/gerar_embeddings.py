import time

from google import genai
from google.genai.errors import APIError
from sqlmodel import Session, func, select

from pedidos_ia.core.config import get_settings
from pedidos_ia.core.db import get_engine
from pedidos_ia.models.produto import Produto
from pedidos_ia.services.embeddings import gerar_embeddings, texto_do_produto

LOTE = 50
PAUSA_S = 35


def main() -> None:
    client = genai.Client(api_key=get_settings().gemini_api_key.get_secret_value())
    sem_embedding = Produto.embedding.is_(None)

    with Session(get_engine()) as session:
        faltam = session.exec(select(func.count(Produto.id)).where(sem_embedding)).one()
        print(f"Faltam {faltam} produtos")

        while faltam > 0:
            produtos = session.exec(
                select(Produto).where(sem_embedding).order_by(Produto.id).limit(LOTE)
            ).all()

            try:
                vetores = gerar_embeddings(
                    client, [texto_do_produto(p) for p in produtos]
                )
            except APIError as e:
                print(f"O Gemini recusou ({e.code}): {e.message}")
                print("O que já foi gerado está salvo. Rode novamente mais tarde.")
                return

            for produto, vetor in zip(produtos, vetores, strict=True):
                produto.embedding = vetor
            session.commit()

            faltam -= len(produtos)
            print(f"Lote salvo, faltam {faltam}")

            if faltam > 0:
                time.sleep(PAUSA_S)


if __name__ == "__main__":
    main()
