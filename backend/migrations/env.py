from alembic import context
from sqlalchemy import create_engine

import models.entities  # noqa: F401  (mendaftarkan tabel)
from config import DATABASE_URL
from data_access.database import Base

with create_engine(DATABASE_URL).connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
