"""ORM model for the reference Example Notes module."""

from __future__ import annotations

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from nazodesk.models.base import Base, IDMixin, TimestampMixin


class Note(IDMixin, TimestampMixin, Base):
    """Simple persisted note demonstrating Nazodesk ORM models."""

    __tablename__ = "example_notes"

    title: Mapped[str] = mapped_column(String(200), nullable=False)
    body: Mapped[str] = mapped_column(Text, default="", nullable=False)
