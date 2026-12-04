"""Base database model class."""
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import declared_attr
from typing import Any

Base = declarative_base()


class BaseMixin:
    """Base mixin for models with primary key."""

    @declared_attr
    def __tablename__(cls) -> str:
        return cls.__name__.lower()

    def to_dict(self) -> dict:
        """Convert model to dictionary."""
        result = {}
        for attr in dir(self):
            if not attr.startswith("_") and not callable(getattr(self, attr)):
                value = getattr(self, attr)
                if not callable(value):
                    result[attr] = value
        return result