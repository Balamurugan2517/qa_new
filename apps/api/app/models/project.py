"""Project model for organizing websites and tests."""
from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    DateTime,
    ForeignKey,
    Text,
    JSON,
    func,
)
from sqlalchemy.orm import relationship
from .base import BaseMixin, Base
from datetime import datetime
from typing import Optional, List


class Project(Base, BaseMixin):
    """Project model for organizing websites and test runs."""

    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, nullable=True)  # For future multi-tenancy
    name = Column(String(255), nullable=False)
    description = Column(Text)
    slug = Column(String(255), unique=True, index=True)

    # Settings
    notification_emails = Column(JSON, default=list)
    default_environment = Column(String(50), default="production")
    retention_days = Column(Integer, default=90)  # Days to keep test data

    # Status
    is_active = Column(Boolean, default=True)
    is_public = Column(Boolean, default=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    created_by = Column(Integer, ForeignKey("user.id"), nullable=False)

    # Relationships
    owner = relationship("User", foreign_keys=[created_by], back_populates="projects")
    websites = relationship("Website", back_populates="project", cascade="all, delete-orphan")
    test_runs = relationship("TestRun", back_populates="project", cascade="all, delete-orphan")