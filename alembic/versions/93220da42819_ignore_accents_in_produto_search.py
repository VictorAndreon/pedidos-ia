"""ignore accents in produto search

Revision ID: 93220da42819
Revises: 936446f393ec
Create Date: 2026-12-25 21:02:26.714985

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "93220da42819"
down_revision: str | Sequence[str] | None = "936446f393ec"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute("CREATE EXTENSION IF NOT EXISTS unaccent")
    op.execute("""
        CREATE FUNCTION sem_acento(texto text) RETURNS text
        LANGUAGE sql IMMUTABLE STRICT PARALLEL SAFE
        AS $$ SELECT public.unaccent('public.unaccent', texto) $$
    """)
    op.drop_index("ix_produto_nome_trgm", table_name="produto")
    op.create_index(
        "ix_produto_nome_trgm",
        "produto",
        [sa.text("sem_acento(nome) gin_trgm_ops")],
        postgresql_using="gin",
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index("ix_produto_nome_trgm", table_name="produto")
    op.create_index(
        "ix_produto_nome_trgm",
        "produto",
        ["nome"],
        postgresql_using="gin",
        postgresql_ops={"nome": "gin_trgm_ops"},
    )
    op.execute("DROP FUNCTION sem_acento(text)")
    op.execute("DROP EXTENSION IF EXISTS unaccent")
