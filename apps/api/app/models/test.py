"""Test definition and execution models."""
from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    DateTime,
    ForeignKey,
    Text,
    JSON,
    Enum,
    func,
)
from sqlalchemy.orm import relationship
from .base import BaseMixin, Base
from datetime import datetime
from typing import Optional, List
import enum


class TestCategory(enum.Enum):
    FUNCTIONAL = "functional"
    UI = "ui"
    PERFORMANCE = "performance"
    SECURITY = "security"
    SEO = "seo"
    ACCESSIBILITY = "accessibility"
    RELIABILITY = "reliability"


class ExecutionMode(enum.Enum):
    AUTOMATED = "automated"
    TOOL_ASSISTED = "tool_assisted"
    MANUAL = "manual"


class TestStatus(enum.Enum):
    PENDING = "pending"
    RUNNING = "running"
    PASSED = "passed"
    FAILED = "failed"
    BLOCKED = "blocked"
    SKIPPED = "skipped"
    INCONCLUSIVE = "inconclusive"
    CANCELLED = "cancelled"


class TestDefinition(Base, BaseMixin):
    """Test definition model - catalog of all 73 test types."""

    id = Column(Integer, primary_key=True, index=True)
    checklist_number = Column(Integer, unique=True, nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    category = Column(Enum(TestCategory), nullable=False)
    priority = Column(String(20), default="medium")  # critical, high, medium, low
    mode = Column(Enum(ExecutionMode), default=ExecutionMode.AUTOMATED)

    # Execution configuration
    default_timeout = Column(Integer, default=300)  # seconds
    requires_auth = Column(Boolean, default=False)
    risk_level = Column(String(20), default="low")  # low, medium, high

    # Tool integration
    adapter_type = Column(String(50))  # playwright, lighthouse, zap, etc.
    tool_name = Column(String(100))  # e.g., "Playwright", "OWASP ZAP"
    tool_version_required = Column(String(50))

    # Prerequisites and constraints
    prerequisites = Column(Text)  # JSON string of prerequisites
    safety_constraints = Column(JSON, default=dict)  # e.g., rate limiting, target scope

    # Metadata
    is_enabled = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    test_executions = relationship("TestExecution", back_populates="test_definition", cascade="all, delete-orphan")
    findings = relationship("Finding", back_populates="test_definition", cascade="all, delete-orphan")


class TestExecution(Base, BaseMixin):
    """Test execution model - individual test run instance."""

    id = Column(Integer, primary_key=True, index=True)
    run_id = Column(String(64), ForeignKey("testrun.id"), nullable=False)  # TestRun ID as string
    test_definition_id = Column(Integer, ForeignKey("testdefinition.id"), nullable=False)
    execution_order = Column(Integer, default=0)

    # Status and timing
    status = Column(Enum(TestStatus), default=TestStatus.PENDING)
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    scheduled_at = Column(DateTime(timezone=True), nullable=True)

    # Duration and resource usage
    duration_seconds = Column(Integer, nullable=True)
    timeout_at = Column(DateTime(timezone=True), nullable=True)

    # Tool details
    tool_version = Column(String(50), nullable=True)
    worker_id = Column(String(100), nullable=True)

    # Results
    passed = Column(Boolean, nullable=True)
    score = Column(Integer, nullable=True)  # Numeric score 0-100
    output_data = Column(JSON, nullable=True)
    error_message = Column(Text, nullable=True)

    # Evidence
    evidence_paths = Column(JSON, default=list)  # Paths to screenshots, traces, logs

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    cancelled_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    test_run = relationship("TestRun", back_populates="executions")
    test_definition = relationship("TestDefinition", back_populates="test_executions")
    findings = relationship("Finding", back_populates="execution", cascade="all, delete-orphan")


class TestProfile(Base, BaseMixin):
    """Pre-defined or custom test profiles."""

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    profile_type = Column(String(50), default="predefined")  # predefined, custom, saved
    risk_policy = Column(String(20), default="normal")  # minimal, normal, aggressive
    require_approval = Column(Boolean, default=False)

    # Test selection
    test_ids = Column(JSON, default=list)  # List of test definition IDs
    exclude_test_ids = Column(JSON, default=list)

    # Schedule
    is_recurring = Column(Boolean, default=False)
    schedule_cron = Column(String(100), nullable=True)  # cron expression

    # Metadata
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    test_runs = relationship("TestRun", back_populates="profile")