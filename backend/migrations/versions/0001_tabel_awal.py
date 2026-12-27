"""tabel awal"""
from alembic import op

from data_access.database import Base
import models.entities  # noqa: F401

revision, down_revision = "0002_studio", None


def upgrade():
    Base.metadata.create_all(op.get_bind())


def downgrade():
    Base.metadata.drop_all(op.get_bind())
