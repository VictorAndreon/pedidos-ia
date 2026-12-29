import sys

from google import genai
from sqlmodel import Session

from pedidos_ia.core.config import get_settings
from pedidos_ia.core.db import get_engine
from pedidos_ia.models.produto import Produto
from pedidos_ia.services.casador import Casador
from pedidos_ia.services.embeddings import gerar_embeddings, texto_da_busca


def mostrar(titulo: str, resultados: list[tuple[Produto, float]]) -> None:
    print(f"  {titulo}")
    for produto, nota in resultados:
        print(f"    {nota:.2f}  {produto.nome} | {produto.marca}")


def main() -> None:
    buscas = sys.argv[1:]
    client = genai.Client(api_key=get_settings().gemini_api_key.get_secret_value())
    vetores = gerar_embeddings(client, [texto_da_busca(b) for b in buscas])

    with Session(get_engine()) as session:
        casador = Casador(session, client)
        juntos = casador.casar(buscas)
        for busca, vetor, junto in zip(buscas, vetores, juntos, strict=True):
            print(f"\n{busca}")
            mostrar("letras", casador.buscar_por_texto(busca, limite=3))
            mostrar("significado", casador.buscar_por_significado(vetor, limite=3))
            mostrar("juntos", junto)


if __name__ == "__main__":
    main()
