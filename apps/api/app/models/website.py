"""Website and access configuration models."""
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


class Website(Base, BaseMixin):
    """Website test target model."""

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("project.id"), nullable=False)
    base_url = Column(String(2048), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    environment = Column(String(50), default="production")  # development, staging, production
    allowed_domains = Column(JSON, default=list)  # List of allowed domains for testing

    # Scope and permissions
    scan_timeout = Column(Integer, default=3600)  # seconds
    max_concurrent_tests = Column(Integer, default=5)
    respect_robots_txt = Column(Boolean, default=True)
    allow_authentication = Column(Boolean, default=False)

    # Status
    is_active = Column(Boolean, default=True)
    last_discovered = Column(DateTime(timezone=True))

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    project = relationship("Project", back_populates="websites")
    access_configs = relationship("AccessConfiguration", back_populates="website", cascade="all, delete-orphan")
    test_runs = relationship("TestRun", back_populates="website", cascade="all, delete-orphan")


class AccessConfiguration(Base, BaseMixin):
    """Access configuration for authenticated website testing."""

    id = Column(Integer, primary_key=True, index=True)
    website_id = Column(Integer, ForeignKey("website.id"), nullable=False)
    auth_type = Column(String(50), default="session")  # session, api_key, oauth, basic_auth
    credential_reference = Column(String(255))  # Reference to secrets storage
    test_account_username = Column(String(255))
    is_temporary = Column(Boolean, default=False)
    expires_at = Column(DateTime(timezone=True), nullable=True)

    # Authentication details (encrypted)
    username = Column(String(255))
    password_hash = Column(String(255), nullable=True)
    api_key = Column(String(255), nullable=True)
    oauth_client_id = Column(String(255), nullable=True)
    oauth_client_secret = Column(String(255), nullable=True)

    # User journey configuration
    login_url = Column(String(2048), nullable=True)
    logout_url = Column(String(2048), nullable=True)
    user_journeys = Column(JSON, default=list)  # List of journey names/paths

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    website = relationship("Website", back_populates="access_configs")