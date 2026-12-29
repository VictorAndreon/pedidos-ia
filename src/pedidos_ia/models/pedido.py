from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from pedidos_ia.models.produto import ProdutoPublico

Unidade = Literal["g", "kg", "ml", "l", "un"]


class ItemPedido(BaseModel):
    nome: str
    quantidade: float = Field(gt=0)
    unidade: Unidade = "un"


class Pedido(BaseModel):
    itens: list[ItemPedido]


class TextoPedido(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    texto: str = Field(min_length=1, max_length=1000)


class Sugestao(BaseModel):
    produto: ProdutoPublico
    nota: float


class ItemCasado(BaseModel):
    item: ItemPedido
    sugestoes: list[Sugestao]


class PedidoCasado(BaseModel):
    itens: list[ItemCasado]
