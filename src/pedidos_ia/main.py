from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlmodel import SQLModel

from pedidos_ia.api import health, pedido, produto
from pedidos_ia.core.config import get_settings
from pedidos_ia.core.db import get_engine
from pedidos_ia.core.erros import ErroLLM

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    get_settings()
    SQLModel.metadata.create_all(get_engine())
    yield


app = FastAPI(title="Pedidos-IA", lifespan=lifespan)


@app.exception_handler(ErroLLM)
async def llm_exception_handler(request: Request, exc: ErroLLM):
    return JSONResponse(
        status_code=502,
        content={"detail": "Falha ao processar o pedido, tente novamente."},
    )


app.include_router(pedido.router)
app.include_router(produto.router)
app.include_router(health.router)