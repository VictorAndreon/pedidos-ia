from google import genai
from google.genai import types

from pedidos_ia.models.produto import Produto

MODELO = "gemini-embedding-2"
DIMENSOES = 768


def texto_do_produto(produto: Produto) -> str:
    return f"title: none | text: {produto.nome} {produto.marca or ''}".strip()


def texto_da_busca(busca: str) -> str:
    return f"task: search result | query: {busca}"


def gerar_embeddings(client: genai.Client, textos: list[str]) -> list[list[float]]:
    resposta = client.models.embed_content(
        model=MODELO,
        contents=[types.UserContent(parts=[types.Part(text=t)]) for t in textos],
        config=types.EmbedContentConfig(output_dimensionality=DIMENSOES),
    )

    return [e.values for e in resposta.embeddings]
