from fastapi import APIRouter

router = APIRouter(
    prefix="/produtos",
    tags=["Produtos"]
)


@router.post("")
def inserir_produto():
    ...
    
@router.get("/{id}")
def busca_produto():
    ...