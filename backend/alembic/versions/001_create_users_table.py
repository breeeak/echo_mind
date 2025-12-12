"""create users table

Revision ID: 001
Revises: 
Create Date: 2025-12-11

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create users table with partial unique indexes."""
    op.create_table(
        'users',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False, primary_key=True),
        sa.Column('phone', sa.String(length=20), nullable=True),
        sa.Column('email', sa.String(length=255), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('role', sa.String(length=50), nullable=False, server_default='free'),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create partial unique indexes for phone and email (only for non-NULL values)
    op.create_index(
        'ix_users_phone',
        'users',
        ['phone'],
        unique=True,
        postgresql_where=sa.text('phone IS NOT NULL')
    )
    
    op.create_index(
        'ix_users_email',
        'users',
        ['email'],
        unique=True,
        postgresql_where=sa.text('email IS NOT NULL')
    )


def downgrade() -> None:
    """Drop users table and its indexes."""
    op.drop_index('ix_users_email', table_name='users', postgresql_where=sa.text('email IS NOT NULL'))
    op.drop_index('ix_users_phone', table_name='users', postgresql_where=sa.text('phone IS NOT NULL'))
    op.drop_table('users')



