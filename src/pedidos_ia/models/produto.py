from pgvector.sqlalchemy import Vector
from sqlmodel import Field, Index, SQLModel, text


class ProdutoBase(SQLModel):
    codigo: str | None = Field(default=None, index=True, unique=True)
    nome: str = Field(min_length=1)
    marca: str | None = None
    categoria: str | None = None


class Produto(ProdutoBase, table=True):
    __table_args__ = (
        Index(
            "ix_produto_embedding",
            "embedding",
            postgresql_using="hnsw",
            postgresql_ops={"embedding": "vector_cosine_ops"},
        ),
        Index(
            "ix_produto_nome_trgm",
            text("sem_acento(nome) gin_trgm_ops"),
            postgresql_using="gin",
        ),
    )
    id: int | None = Field(default=None, primary_key=True)
    embedding: list[float] | None = Field(default=None, sa_type=Vector(768))


class ProdutoCriar(ProdutoBase):
    pass


class ProdutoPublico(ProdutoBase):
    id: int
