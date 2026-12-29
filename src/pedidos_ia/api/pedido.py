from typing import Annotated

from fastapi import APIRouter, Depends

from pedidos_ia.models.pedido import Pedido, PedidoCasado, TextoPedido
from pedidos_ia.services.casador import Casador, get_casador
from pedidos_ia.services.extrator import ExtratorDePedido, get_extrator

router = APIRouter(prefix="/pedidos", tags=["pedidos"])


@router.post("/extrair")
async def extrair_pedido(
    texto: TextoPedido, extrator: Annotated[ExtratorDePedido, Depends(get_extrator)]
) -> Pedido:
    return await extrator.extrair(texto.texto)


@router.post("/casar")
def casar_pedido(
    pedido: Pedido, casador: Annotated[Casador, Depends(get_casador)]
) -> PedidoCasado:
    return casador.casar_pedido(pedido)
