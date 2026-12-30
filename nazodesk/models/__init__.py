"""ORM models package.

Application and module models inheriting from ``Base`` are registered on
``Base.metadata`` and discovered automatically by Alembic once imported.
"""

from nazodesk.models.base import Base, IDMixin, TimestampMixin

__all__ = ["Base", "IDMixin", "TimestampMixin"]
