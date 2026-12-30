"""SQLAlchemy 2.x database engine, SQLite configuration, and session management."""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from sqlalchemy import Engine, MetaData, create_engine, event, text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from nazodesk.config.settings import Settings, get_settings
from nazodesk.core.exceptions import DatabaseConnectionError, DatabaseError
from nazodesk.core.logging_config import get_logger

logger = get_logger(__name__)

# Deterministic constraint naming convention required for reliable Alembic SQLite batch migrations.
NAMING_CONVENTION: dict[str, str] = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    """Declarative base class for SQLAlchemy ORM models."""

    metadata = MetaData(naming_convention=NAMING_CONVENTION)


def _is_sqlite_url(database_url: str) -> bool:
    return make_url(database_url).drivername.startswith("sqlite")


def _is_in_memory_sqlite(database_url: str) -> bool:
    url = make_url(database_url)
    return url.drivername.startswith("sqlite") and (url.database in (None, "", ":memory:"))


def _configure_sqlite_pragmas(dbapi_connection: Any, *, in_memory: bool) -> None:
    """Apply safe, high-integrity SQLite PRAGMAs on each new DBAPI connection."""
    cursor = dbapi_connection.cursor()
    try:
        cursor.execute("PRAGMA foreign_keys = ON;")
        if not in_memory:
            cursor.execute("PRAGMA journal_mode = WAL;")
            cursor.execute("PRAGMA synchronous = NORMAL;")
            cursor.execute("PRAGMA busy_timeout = 5000;")
    finally:
        cursor.close()


class DatabaseManager:
    """Manages SQLAlchemy engine lifecycle, connection testing, and transactional sessions."""

    def __init__(self, database_url: str, *, echo: bool = False) -> None:
        self._database_url = database_url
        self._echo = echo
        self._engine: Engine | None = None
        self._session_factory: sessionmaker[Session] | None = None

    @classmethod
    def from_settings(cls, settings: Settings | None = None) -> DatabaseManager:
        """Create a DatabaseManager configured from application settings."""
        cfg = settings or get_settings()
        return cls(database_url=cfg.resolved_database_url, echo=cfg.database_echo)

    @property
    def database_url(self) -> str:
        """Return the configured SQLAlchemy database URL."""
        return self._database_url

    @property
    def engine(self) -> Engine:
        """Lazily create and return the SQLAlchemy Engine."""
        if self._engine is None:
            self._engine = self._create_engine()
            self._session_factory = sessionmaker(
                bind=self._engine,
                autoflush=False,
                autocommit=False,
                expire_on_commit=False,
            )
        return self._engine

    @property
    def session_factory(self) -> sessionmaker[Session]:
        """Return the configured sessionmaker."""
        _ = self.engine
        assert self._session_factory is not None
        return self._session_factory

    def _create_engine(self) -> Engine:
        try:
            url = make_url(self._database_url)
            is_sqlite = _is_sqlite_url(self._database_url)
            in_memory = _is_in_memory_sqlite(self._database_url)

            if is_sqlite and not in_memory and url.database:
                db_file = Path(url.database)
                db_file.parent.mkdir(parents=True, exist_ok=True)

            connect_args: dict[str, Any] = {}
            if is_sqlite:
                connect_args["check_same_thread"] = False

            engine = create_engine(
                self._database_url,
                echo=self._echo,
                future=True,
                pool_pre_ping=True,
                connect_args=connect_args,
            )

            if is_sqlite:

                @event.listens_for(engine, "connect")
                def _on_connect(dbapi_connection: Any, _connection_record: Any) -> None:
                    _configure_sqlite_pragmas(dbapi_connection, in_memory=in_memory)

            logger.info("SQLAlchemy engine created for backend '%s'", url.drivername)
            return engine
        except SQLAlchemyError as exc:
            raise DatabaseConnectionError(
                "Failed to initialize database engine.",
                details={"error": str(exc)},
            ) from exc

    def initialize(self) -> None:
        """Initialize the database, verify connectivity, and create registered metadata."""
        try:
            Base.metadata.create_all(bind=self.engine)
            self.test_connection()
            logger.info("Database initialization verified successfully.")
        except DatabaseError:
            raise
        except SQLAlchemyError as exc:
            raise DatabaseError(
                "Failed to initialize database schema.",
                details={"error": str(exc)},
            ) from exc

    def test_connection(self) -> bool:
        """Verify database connectivity by executing a lightweight probe query."""
        try:
            with self.engine.connect() as connection:
                result = connection.execute(text("SELECT 1")).scalar_one()
                if result != 1:
                    raise DatabaseConnectionError("Database probe query returned unexpected value.")
            return True
        except DatabaseConnectionError:
            raise
        except SQLAlchemyError as exc:
            raise DatabaseConnectionError(
                "Unable to connect to the configured database.",
                details={"error": str(exc)},
            ) from exc

    @contextmanager
    def session_scope(self) -> Iterator[Session]:
        """Provide a transactional SQLAlchemy session scope."""
        session = self.session_factory()
        try:
            yield session
            session.commit()
        except SQLAlchemyError as exc:
            session.rollback()
            raise DatabaseError(
                "Database transaction failed and was rolled back.",
                details={"error": str(exc)},
            ) from exc
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def dispose(self) -> None:
        """Release all pooled database connections cleanly."""
        if self._engine is not None:
            self._engine.dispose()
            self._engine = None
            self._session_factory = None
            logger.info("Database engine connections disposed.")
