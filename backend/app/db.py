from collections.abc import Iterator
from decimal import Decimal
from typing import Annotated

from sqlalchemy import Numeric, create_engine, event
from sqlalchemy.orm import DeclarativeBase, Session, mapped_column, sessionmaker

from app.config import settings


class Base(DeclarativeBase):
    pass


# Money is stored as DECIMAL(12,2) — never floats in the database.
Money = Annotated[Decimal, mapped_column(Numeric(12, 2))]


def connect_args(url: str) -> dict:
    """Driver options shared by the app and Alembic."""
    if url.startswith("sqlite"):
        return {"check_same_thread": False}
    if settings.db_ssl:
        import ssl

        return {"ssl": ssl.create_default_context()}  # verifies the server against the system CA store
    return {}


def make_engine(url: str):
    kwargs: dict = {"echo": settings.sql_echo, "future": True, "connect_args": connect_args(url)}
    if not url.startswith("sqlite"):
        # small pool: one gym's traffic needs a handful of connections
        kwargs.update(pool_pre_ping=True, pool_recycle=3600, pool_size=settings.db_pool_size, max_overflow=settings.db_pool_size)
    eng = create_engine(url, **kwargs)
    if url.startswith("sqlite"):

        @event.listens_for(eng, "connect")
        def _fk(dbapi_conn, _):  # enforce FKs in SQLite like MySQL/InnoDB does
            dbapi_conn.execute("PRAGMA foreign_keys=ON")

    return eng


engine = make_engine(settings.database_url)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def get_db() -> Iterator[Session]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
