from pgvector.sqlalchemy import Vector
from sqlmodel import Field, SQLModel


class ProdutoBase(SQLModel):
    codigo: str | None = Field(default=None, index=True, unique=True)
    nome: str = Field(min_length=1)
    marca: str | None = None
    categoria: str | None = None


class Produto(ProdutoBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    embedding: list[float] | None = Field(default=None, sa_type=Vector(768))


class ProdutoCriar(ProdutoBase):
    pass
