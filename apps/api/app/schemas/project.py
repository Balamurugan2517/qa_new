"""Pydantic schemas for project API endpoints."""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class ProjectBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None


class ProjectCreate(ProjectBase):
    pass


class ProjectUpdate(ProjectBase):
    is_active: Optional[bool] = None


class ProjectResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    slug: str
    is_active: bool
    organization_id: Optional[int] = None
    retention_days: int = 90
    created_at: datetime
    updated_at: Optional[datetime] = None
    websites_count: int = 0
    test_runs_count: int = 0

    class Config:
        from_attributes = True