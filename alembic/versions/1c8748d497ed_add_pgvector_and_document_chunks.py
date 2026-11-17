"""add_pgvector_and_document_chunks

Revision ID: 1c8748d497ed
Revises: 346c36ac5c93
Create Date: 2026-11-17 12:04:34.662279

"""
from typing import Sequence, Union  # noqa: UP035

import sqlalchemy as sa
from alembic import op
from pgvector.sqlalchemy import Vector

# revision identifiers, used by Alembic.
revision: str = '1c8748d497ed'
down_revision: Union[str, Sequence[str], None] = '346c36ac5c93'  # noqa: UP007
branch_labels: Union[str, Sequence[str], None] = None  # noqa: UP007
depends_on: Union[str, Sequence[str], None] = None  # noqa: UP007

def upgrade():
    # 1. Enable the pgvector extension in PostgreSQL
    op.execute("CREATE EXTENSION IF NOT EXISTS vector;")

    # 2. Create the document_chunks table
    op.create_table(
        'document_chunks',
        sa.Column('id', sa.UUID(), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('document_id', sa.UUID(), sa.ForeignKey('documents.id', ondelete='CASCADE'), nullable=False),
        sa.Column('chunk_index', sa.Integer(), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('embedding', Vector(1536), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now())
    )


def downgrade():
    op.drop_table('document_chunks')
    op.execute("DROP EXTENSION IF EXISTS vector;")
