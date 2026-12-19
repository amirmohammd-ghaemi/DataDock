"""Add profile image mimetype

Revision ID: 5c30e673e325
Revises: 4c96d59321a1
Create Date: 2026-12-15 01:10:36.345652

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '5c30e673e325'
down_revision = '4c96d59321a1'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('user', schema=None) as batch_op:
        batch_op.add_column(
            sa.Column(
                'profile_image_mimetype',
                sa.String(length=50),
                nullable=True
            )
        )

    # ### end Alembic commands ###


def downgrade():
    with op.batch_alter_table('user', schema=None) as batch_op:
        batch_op.drop_column('profile_image_mimetype')

    # ### end Alembic commands ###
