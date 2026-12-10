from typing import Literal
from pydantic import BaseModel, Field, ValidationError

Unidade = Literal["g", "kg", "ml", "l", "un"]

class ItemPedido(BaseModel):
    nome: str
    quantidade: float = Field(gt=0)
    unidade: Unidade = "un"
    
class Pedido(BaseModel):
    itens: list[ItemPedido]
    
   
   
   
if __name__ == "__main__":
    try:
        Pedido.model_validate_json('{"itens": [{"nome": "leite", "quantidade": 1, "unidade": "kg"}]}')
        print("Tudo Correto.")
    except ValidationError as e:
        print(e)