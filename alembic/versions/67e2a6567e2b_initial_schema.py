"""initial schema

Revision ID: 67e2a6567e2b
Revises: 
Create Date: 2026-05-17 19:34:43.206916

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '67e2a6567e2b'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_column('documents', 'original_filename')
    op.alter_column('documents', 'filename', server_default=None)


def downgrade() -> None:
    op.alter_column('documents', 'filename', server_default="''")
    op.add_column('documents', sa.Column('original_filename', sa.TEXT(), autoincrement=False, nullable=False))
