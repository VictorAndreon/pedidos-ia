from fastapi import APIRouter

from pedidos_ia.models.pedido import ItemPedido, Pedido, TextoPedido

router = APIRouter(
    prefix="/pedidos",
    tags=["pedidos"]
)

@router.post("/extrair")
async def extrair_pedido(texto: TextoPedido) -> Pedido:
    item_pedido = ItemPedido(nome="teste", quantidade=1, unidade="g")
    return Pedido(itens=[item_pedido])