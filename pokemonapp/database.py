import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from typing import Generator

from pokemonapp.models.base import Base


def get_database_url() -> str:
    return os.getenv(
        "DATABASE_URL",
        "postgresql://pokemonuser:pokemonpass@localhost:5433/pokemondb"
    )


def create_db_engine():
    database_url = get_database_url()
    return create_engine(database_url, echo=False)


def get_session_factory():
    engine = create_db_engine()
    return sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db_session() -> Generator[Session, None, None]:
    SessionLocal = get_session_factory()
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def init_db():
    engine = create_db_engine()
    Base.metadata.create_all(bind=engine)

