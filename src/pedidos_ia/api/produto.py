from fastapi import APIRouter, HTTPException

from pedidos_ia.core.db import SessionDep
from pedidos_ia.models.produto import Produto, ProdutoCriar, ProdutoPublico

router = APIRouter(prefix="/produtos", tags=["produtos"])


@router.post("", status_code=201)
def criar_produto(dados: ProdutoCriar, session: SessionDep) -> ProdutoPublico:
    produto = Produto.model_validate(dados)
    session.add(produto)
    session.commit()
    session.refresh(produto)
    return produto


@router.get("/{produto_id}")
def buscar_produto(produto_id: int, session: SessionDep) -> ProdutoPublico:
    produto = session.get(Produto, produto_id)
    if produto is None:
        raise HTTPException(status_code=404, detail="Produto não encontrado.")
    return produto
