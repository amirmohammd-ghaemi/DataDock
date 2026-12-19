"""Change profile image to binary

Revision ID: 4c96d59321a1
Revises: 1edc2b6d6f7c
Create Date: 2026-12-15 00:24:21.424873

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '4c96d59321a1'
down_revision = '1edc2b6d6f7c'
branch_labels = None
depends_on = None





def upgrade():
    with op.batch_alter_table('user', schema=None) as batch_op:
        batch_op.alter_column(
            'profile_image',
            existing_type=sa.VARCHAR(length=255),
            type_=sa.LargeBinary(),
            existing_nullable=True
        )
    # ### end Alembic commands ###


def downgrade():
    with op.batch_alter_table('user', schema=None) as batch_op:
        batch_op.alter_column(
            'profile_image',
            existing_type=sa.LargeBinary(),
            type_=sa.VARCHAR(length=255),
            existing_nullable=True
        )
    # ### end Alembic commands ###
