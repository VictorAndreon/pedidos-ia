from sqlmodel import SQLModel, Field


class Produto(SQLModel, table=True):
    id: int | None = Field(primary_key=True, default=None)
    nome: str
    marca: str | None = None
    categoria: str | None = None