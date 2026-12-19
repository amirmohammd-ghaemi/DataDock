"""Add profile image to user

Revision ID: 1edc2b6d6f7c
Revises: 4953a83b54ae
"""

from alembic import op
import sqlalchemy as sa


revision = '1edc2b6d6f7c'
down_revision = '4953a83b54ae'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        'user',
        sa.Column('profile_image', sa.String(length=255), nullable=True)
    )


def downgrade():
    op.drop_column('user', 'profile_image')