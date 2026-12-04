"""User and authentication models."""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship
from .base import BaseMixin, Base
from datetime import datetime
from typing import Optional, List


class User(Base, BaseMixin):
    """User model for authentication and authorization."""

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255))
    full_name = Column(String(255))
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)
    role = Column(String(50), default="qa_engineer")  # admin, qa_engineer, developer, viewer

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_login_at = Column(DateTime(timezone=True))

    # Relationships
    projects = relationship("Project", back_populates="owner")
    test_runs = relationship("TestRun", foreign_keys="TestRun.created_by", back_populates="created_by_user")
    findings = relationship("Finding", foreign_keys="Finding.created_by", back_populates="created_by_user")


class UserProfile(Base, BaseMixin):
    """Extended user profile with preferences."""

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("user.id"), unique=True)
    preferred_language = Column(String(10), default="en")
    theme = Column(String(20), default="light")  # light, dark, system
    notification_settings = Column(String, default="{}")

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())