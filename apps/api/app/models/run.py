"""Test run model for tracking test executions."""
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
import uuid
import enum


class RunStatus(enum.Enum):
    QUEUED = "queued"
    PENDING = "pending"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    TIMEOUT = "timeout"


class TestRun(Base, BaseMixin):
    """Main test run model for tracking a complete scan."""

    id = Column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(Integer, ForeignKey("project.id"), nullable=False)
    website_id = Column(Integer, ForeignKey("website.id"), nullable=False)
    profile_id = Column(Integer, ForeignKey("testprofile.id"), nullable=True)

    # Scope and configuration
    target_url = Column(String(2048), nullable=False)
    environment = Column(String(50), default="production")
    test_config = Column(JSON, default=dict)  # Additional configuration

    # Execution details
    status = Column(Enum(RunStatus), default=RunStatus.QUEUED)
    priority = Column(String(20), default="normal")  # low, normal, high, urgent

    # Timing
    scheduled_at = Column(DateTime(timezone=True), nullable=True)
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    cancelled_at = Column(DateTime(timezone=True), nullable=True)

    # Duration
    duration_seconds = Column(Integer, nullable=True)
    timeout_at = Column(DateTime(timezone=True), nullable=True)

    # Resource usage
    worker_node = Column(String(100), nullable=True)
    container_id = Column(String(128), nullable=True)

    # Results summary
    total_tests = Column(Integer, default=0)
    passed_count = Column(Integer, default=0)
    failed_count = Column(Integer, default=0)
    skipped_count = Column(Integer, default=0)
    blocked_count = Column(Integer, default=0)
    inconclusive_count = Column(Integer, default=0)

    # Progress
    progress_percent = Column(Integer, default=0)
    tests_completed = Column(Integer, default=0)

    # Execution mode
    execution_mode = Column(String(20), default="auto")  # auto, manual, scheduled
    approval_required = Column(Boolean, default=False)
    approved_by = Column(Integer, ForeignKey("user.id"), nullable=True)
    approved_at = Column(DateTime(timezone=True), nullable=True)

    # Cancellation
    can_cancel = Column(Boolean, default=True)
    cancellation_reason = Column(Text, nullable=True)

    # Output
    report_id = Column(String(64), nullable=True)
    results_json_path = Column(String(512), nullable=True)

    # Metadata
    correlation_id = Column(String(64), default=lambda: str(uuid.uuid4()))
    created_by = Column(Integer, ForeignKey("user.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    project = relationship("Project", back_populates="test_runs")
    website = relationship("Website", back_populates="test_runs")
    profile = relationship("TestProfile", back_populates="test_runs")
    executions = relationship(
        "TestExecution",
        primaryjoin="TestExecution.run_id == TestRun.id",
        back_populates="test_run",
        cascade="all, delete-orphan",
        lazy="dynamic",
    )
    created_by_user = relationship("User", foreign_keys=[created_by], back_populates="test_runs")
    approved_by_user = relationship("User", foreign_keys=[approved_by])