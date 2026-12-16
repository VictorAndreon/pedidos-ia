from typing import Annotated

from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse

from pedidos_ia.config import Settings, get_settings
from pedidos_ia.erros import ErroLLM
from pedidos_ia.modelos import ItemPedido, Pedido, TextoPedido

app = FastAPI(title="Pedidos-IA")


@app.exception_handler(ErroLLM)
async def llm_exception_handler(request: Request, exc: ErroLLM):
    return JSONResponse(
        status_code=502,
        content={"detail": "Falha ao processar o pedido, tente novamente."},
    )


@app.get("/health")
async def health(
    settings: Annotated[Settings, Depends(get_settings)],
) -> dict[str, str]:
    return {"status": "ok", "ambiente": settings.app_env}


@app.post("/pedidos/extrair")
async def extrair_pedido(texto: TextoPedido) -> Pedido:
    item_pedido = ItemPedido(nome="teste", quantidade=1, unidade="g")
    # if True:
    #     raise ErroLLM()
    return Pedido(itens=[item_pedido])
