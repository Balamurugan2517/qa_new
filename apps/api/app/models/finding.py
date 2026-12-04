"""Finding model for test results and defects."""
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


class FindingSeverity(enum.Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFORMATIONAL = "informational"


class FindingStatus(enum.Enum):
    OPEN = "open"
    FALSE_POSITIVE = "false_positive"
    RESOLVED = "resolved"
    WONT_FIX = "wont_fix"
    DUPLICATE = "duplicate"
    IN_PROGRESS = "in_progress"


class Finding(Base, BaseMixin):
    """Finding model for test defects and issues."""

    id = Column(Integer, primary_key=True, index=True)
    execution_id = Column(Integer, ForeignKey("testexecution.id"), nullable=False)
    test_definition_id = Column(Integer, ForeignKey("testdefinition.id"), nullable=False)
    run_id = Column(String(64), nullable=False)  # Denormalized for queries

    # Finding details
    title = Column(String(512), nullable=False)
    description = Column(Text, nullable=False)
    severity = Column(Enum(FindingSeverity), nullable=False)
    confidence = Column(String(20), default="medium")  # high, medium, low

    # Impact
    impact = Column(JSON, default=dict)  # e.g., {"type": "security", "risk": "data_exposure"}

    # Location
    affected_url = Column(String(2048), nullable=True)
    affected_component = Column(String(255), nullable=True)
    affected_endpoint = Column(String(512), nullable=True)

    # Evidence
    evidence_paths = Column(JSON, default=list)  # Screenshots, traces, logs
    evidence_excluded = Column(Boolean, default=False)  # If evidence was redacted
    raw_output = Column(Text, nullable=True)  # Non-sensitive raw output

    # Remediation
    recommended_fix = Column(Text, nullable=True)
    remediation_status = Column(String(50), default="pending")  # pending, in_progress, done

    # Status and tracking
    status = Column(Enum(FindingStatus), default=FindingStatus.OPEN)
    is_duplicate_of = Column(Integer, nullable=True)  # ID of original finding

    # Assignment
    created_by = Column(Integer, ForeignKey("user.id"), nullable=False)
    assigned_to = Column(Integer, ForeignKey("user.id"), nullable=True)
    reviewer = Column(Integer, ForeignKey("user.id"), nullable=True)

    # Timing
    first_detected_at = Column(DateTime(timezone=True), server_default=func.now())
    last_detected_at = Column(DateTime(timezone=True), nullable=True)
    resolved_at = Column(DateTime(timezone=True), nullable=True)
    closed_at = Column(DateTime(timezone=True), nullable=True)

    # Historical tracking
    detection_history = Column(JSON, default=list)  # List of detections across runs
    related_findings = Column(JSON, default=list)  # IDs of related findings

    # Metadata
    tags = Column(JSON, default=list)  # Custom tags for categorization
    custom_fields = Column(JSON, default=dict)  # User-defined fields
    notes = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    execution = relationship("TestExecution", back_populates="findings", lazy="joined")
    test_definition = relationship("TestDefinition", back_populates="findings", lazy="joined")
    created_by_user = relationship("User", foreign_keys=[created_by], back_populates="findings", overlaps="findings")
    assigned_to_user = relationship("User", foreign_keys=[assigned_to], backref="findings_assigned")
    reviewer_user = relationship("User", foreign_keys=[reviewer], backref="findings_reviewed")