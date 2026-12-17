from sqlmodel import Field, SQLModel


class ProdutoBase(SQLModel):
    nome: str = Field(min_length=1)
    marca: str | None = None
    categoria: str | None = None


class Produto(ProdutoBase, table=True):
    id: int | None = Field(default=None, primary_key=True)


class ProdutoCriar(ProdutoBase):
    pass
