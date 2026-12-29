from google import genai
from google.genai.errors import APIError
from sqlmodel import Session, func, select

from pedidos_ia.core.db import SessionDep
from pedidos_ia.core.erros import ErroLLM
from pedidos_ia.core.llm import get_client
from pedidos_ia.models.pedido import ItemCasado, Pedido, PedidoCasado, Sugestao
from pedidos_ia.models.produto import Produto, ProdutoPublico
from pedidos_ia.services.embeddings import gerar_embeddings, texto_da_busca

CANDIDATOS = 20


class Casador:
    def __init__(self, session: Session, client: genai.Client):
        self.session = session
        self.client = client

    def buscar_por_texto(self, busca: str, limite: int) -> list[tuple[Produto, float]]:
        nome = func.sem_acento(Produto.nome)
        alvo = func.sem_acento(busca)
        nota = func.word_similarity(alvo, nome)
        consulta = (
            select(Produto, nota)
            .where(nome.op("%>")(alvo))
            .order_by(nota.desc(), func.similarity(alvo, nome).desc())
            .limit(limite)
        )
        return self.session.exec(consulta).all()

    def buscar_por_significado(
        self, vetor: list[float], limite: int
    ) -> list[tuple[Produto, float]]:
        distancia = Produto.embedding.cosine_distance(vetor)
        consulta = (
            select(Produto, 1 - distancia)
            .where(Produto.embedding.is_not(None))
            .order_by(distancia)
            .limit(limite)
        )
        return self.session.exec(consulta).all()

    def casar(
        self, buscas: list[str], limite: int = 3
    ) -> list[list[tuple[Produto, float]]]:
        if not buscas:
            return []
        try:
            vetores = gerar_embeddings(self.client, [texto_da_busca(b) for b in buscas])
        except APIError as e:
            raise ErroLLM("Falha ao gerar os embeddings da busca.") from e
        return [
            self._juntar(busca, vetor, limite)
            for busca, vetor in zip(buscas, vetores, strict=True)
        ]

    def casar_pedido(self, pedido: Pedido) -> PedidoCasado:
        resultados = self.casar([item.nome for item in pedido.itens])
        itens = []
        for item, encontrados in zip(pedido.itens, resultados, strict=True):
            sugestoes = [
                Sugestao(
                    produto=ProdutoPublico.model_validate(produto),
                    nota=round(nota, 2),
                )
                for produto, nota in encontrados
            ]
            itens.append(ItemCasado(item=item, sugestoes=sugestoes))
        return PedidoCasado(itens=itens)

    def _juntar(
        self, busca: str, vetor: list[float], limite: int
    ) -> list[tuple[Produto, float]]:
        produtos: dict[int, Produto] = {}
        letras: dict[int, float] = {}
        significado: dict[int, float] = {}

        for produto, nota in self.buscar_por_texto(busca, CANDIDATOS):
            produtos[produto.id] = produto
            letras[produto.id] = nota
        for produto, nota in self.buscar_por_significado(vetor, CANDIDATOS):
            produtos[produto.id] = produto
            significado[produto.id] = nota

        def notas(id_: int) -> tuple[float, float]:
            do_significado = significado.get(id_, 0)
            return max(letras.get(id_, 0), do_significado), do_significado

        melhores = sorted(produtos, key=notas, reverse=True)[:limite]
        return [(produtos[id_], notas(id_)[0]) for id_ in melhores]


def get_casador(session: SessionDep) -> Casador:
    return Casador(session, get_client())
