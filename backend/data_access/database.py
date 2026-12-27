from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker


class Base(DeclarativeBase):
    pass


def make_session_factory(url: str):
    engine = create_engine(url, pool_pre_ping=True)
    if url.startswith("sqlite"):  # dipakai saat testing
        event.listen(engine, "connect", lambda c, _: c.execute("PRAGMA foreign_keys=ON"))
    return sessionmaker(engine, expire_on_commit=False)
