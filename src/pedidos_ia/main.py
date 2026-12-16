from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from pedidos_ia.core.erros import ErroLLM

from pedidos_ia.api import health, pedido

app = FastAPI(title="Pedidos-IA")


@app.exception_handler(ErroLLM)
async def llm_exception_handler(request: Request, exc: ErroLLM):
    return JSONResponse(
        status_code=502,
        content={"detail": "Falha ao processar o pedido, tente novamente."},
    )


app.include_router(pedido.router)
app.include_router(health.router)
