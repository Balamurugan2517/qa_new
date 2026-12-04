"""Pydantic schemas for test-related API endpoints."""
from pydantic import BaseModel, HttpUrl, Field
from typing import Optional, List, Literal
from datetime import datetime
from enum import Enum


class TestStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    PASSED = "passed"
    FAILED = "failed"
    BLOCKED = "blocked"
    SKIPPED = "skipped"
    INCONCLUSIVE = "inconclusive"
    CANCELLED = "cancelled"


class TestCategory(str, Enum):
    FUNCTIONAL = "functional"
    UI = "ui"
    PERFORMANCE = "performance"
    SECURITY = "security"
    SEO = "seo"
    ACCESSIBILITY = "accessibility"
    RELIABILITY = "reliability"


class ExecutionMode(str, Enum):
    AUTOMATED = "automated"
    TOOL_ASSISTED = "tool_assisted"
    MANUAL = "manual"


class TestDefinitionBase(BaseModel):
    name: str
    category: TestCategory
    priority: Literal["critical", "high", "medium", "low"]
    mode: ExecutionMode
    description: Optional[str] = None
    prerequisites: Optional[str] = None
    default_timeout: int = Field(default=300, description="Timeout in seconds")


class TestDefinition(TestDefinitionBase):
    id: int
    checklist_number: int

    class Config:
        from_attributes = True


class TestDefinitionResponse(TestDefinitionBase):
    id: int
    checklist_number: int

    class Config:
        from_attributes = True


class TestCaseBase(BaseModel):
    test_definition_id: int
    input_data: Optional[dict] = None
    expected_result: Optional[str] = None


class TestCase(TestCaseBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class TestExecutionBase(BaseModel):
    run_id: int
    test_definition_id: int
    execution_order: int


class TestExecution(TestExecutionBase):
    id: int
    status: TestStatus
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    duration_seconds: Optional[float] = None
    tool_version: Optional[str] = None
    error_message: Optional[str] = None

    class Config:
        from_attributes = True


class FindingSeverity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFORMATIONAL = "informational"


class FindingBase(BaseModel):
    execution_id: int
    test_definition_id: int
    title: str
    description: str = Field(..., min_length=10)
    severity: FindingSeverity
    affected_url: Optional[HttpUrl] = None
    evidence_path: Optional[str] = None
    reproduction_steps: Optional[str] = None
    recommended_fix: Optional[str] = None
    confidence: Literal["high", "medium", "low"] = "medium"


class Finding(FindingBase):
    id: int
    status: Literal["open", "false_positive", "resolved", "wont_fix"] = "open"
    first_detected_at: datetime
    last_detected_at: Optional[datetime] = None
    created_by: Optional[int] = None
    assigned_to: Optional[int] = None
    comments: Optional[List[dict]] = None

    class Config:
        from_attributes = True


class TestProfileBase(BaseModel):
    name: str
    description: Optional[str] = None
    test_ids: List[int]
    risk_policy: Literal["low", "medium", "high"] = "medium"


class TestProfile(TestProfileBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class TestRunCreate(BaseModel):
    website_id: int
    profile_id: Optional[int] = None
    test_ids: Optional[List[int]] = None
    target_url: HttpUrl
    environment: Literal["development", "staging", "production"] = "production"


class TestRunResponse(BaseModel):
    id: str
    website_id: int
    profile_id: Optional[int] = None
    target_url: str
    environment: str
    status: str
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    duration_seconds: Optional[float] = None
    total_tests: int
    passed_count: int = 0
    failed_count: int = 0
    skipped_count: int = 0
    blocked_count: int = 0
    progress_percent: int = 0

    class Config:
        from_attributes = True


class TestRun(BaseModel):
    id: str
    website_id: int
    profile_id: Optional[int] = None
    target_url: str
    environment: str
    status: str
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    duration_seconds: Optional[float] = None
    total_tests: int
    passed_count: int = 0
    failed_count: int = 0
    skipped_count: int = 0
    blocked_count: int = 0
    progress_percent: int = 0

    class Config:
        from_attributes = True
