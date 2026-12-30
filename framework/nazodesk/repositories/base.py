"""Generic SQLAlchemy 2.x repository base class."""

from __future__ import annotations

from typing import Any, Generic, TypeVar

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from nazodesk.core.database import Base

ModelT = TypeVar("ModelT", bound=Base)


class BaseRepository(Generic[ModelT]):
    """Reusable generic CRUD repository bound to a SQLAlchemy ``Session``."""

    def __init__(self, session: Session, model: type[ModelT]) -> None:
        self._session = session
        self._model = model

    @property
    def session(self) -> Session:
        """Return the active SQLAlchemy session."""
        return self._session

    @property
    def model(self) -> type[ModelT]:
        """Return the ORM model class managed by this repository."""
        return self._model

    def get_by_id(self, entity_id: Any) -> ModelT | None:
        """Return the entity matching ``entity_id``, or ``None`` if not found."""
        return self._session.get(self._model, entity_id)

    def list_all(self, *, offset: int = 0, limit: int | None = None) -> list[ModelT]:
        """Return entities with optional offset and limit pagination."""
        stmt = select(self._model).offset(offset)
        if limit is not None:
            stmt = stmt.limit(limit)
        return list(self._session.scalars(stmt).all())

    def add(self, entity: ModelT) -> ModelT:
        """Stage a new entity for insertion and flush so generated keys are available."""
        self._session.add(entity)
        self._session.flush()
        return entity

    def delete(self, entity: ModelT) -> None:
        """Delete an existing entity from the session."""
        self._session.delete(entity)
        self._session.flush()

    def count(self) -> int:
        """Return the total number of rows for this model."""
        stmt = select(func.count()).select_from(self._model)
        return int(self._session.execute(stmt).scalar_one())

    def exists(self, entity_id: Any) -> bool:
        """Return ``True`` if an entity with ``entity_id`` exists."""
        return self.get_by_id(entity_id) is not None
