"""partner.kind, sponsor, collaborator or partner.

Every partner there is stays a partner, which is how it was shown.

Revision ID: partners0002
Revises: partners0001
"""

import sqlalchemy as sa
from alembic import op

revision = "partners0002"
down_revision = "partners0001"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "partner",
        sa.Column(
            "kind", sa.String(length=20), nullable=False, server_default="partner"
        ),
    )


def downgrade():
    op.drop_column("partner", "kind")
