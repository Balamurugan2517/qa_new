"""Projects and Websites API endpoints backed by SQLAlchemy."""
import re
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.errors import ErrorCode, UWTPException
from app.db.session import get_db
from app.models.finding import Finding, FindingStatus
from app.models.project import Project
from app.models.run import TestRun
from app.models.user import User
from app.models.website import Website
from app.testing.safety import validate_target_url

router = APIRouter()


class ProjectCreateBody(BaseModel):
    name: str
    description: Optional[str] = None
    default_environment: str = "production"
    base_url: Optional[str] = None
    allowed_domains: Optional[List[str]] = None


class ProjectUpdateBody(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    default_environment: Optional[str] = None
    is_active: Optional[bool] = None


class WebsiteCreateBody(BaseModel):
    name: str
    base_url: str
    description: Optional[str] = None
    environment: str = "production"
    allowed_domains: List[str] = []
    respect_robots_txt: bool = True
    allow_authentication: bool = False


def _slugify(name: str) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "project"
    return base


def _get_default_user_id(db: Session) -> int:
    user = db.query(User).first()
    if not user:
        user = User(email="admin@uwtp.local", full_name="UWTP Administrator", role="admin", is_active=True)
        db.add(user)
        db.commit()
        db.refresh(user)
    return user.id


def _serialize_project(p: Project, db: Session) -> dict:
    websites = db.query(Website).filter(Website.project_id == p.id).all()
    runs = db.query(TestRun).filter(TestRun.project_id == p.id).order_by(TestRun.created_at.desc()).all()
    run_ids = [r.id for r in runs]
    open_issues = 0
    if run_ids:
        open_issues = (
            db.query(Finding)
            .filter(Finding.run_id.in_(run_ids), Finding.status == FindingStatus.OPEN)
            .count()
        )
    return {
        "id": p.id,
        "name": p.name,
        "description": p.description,
        "slug": p.slug,
        "default_environment": p.default_environment,
        "is_active": p.is_active,
        "created_at": p.created_at.isoformat() if p.created_at else None,
        "websites": [
            {
                "id": w.id,
                "name": w.name,
                "base_url": w.base_url,
                "environment": w.environment,
                "allowed_domains": w.allowed_domains or [],
                "respect_robots_txt": w.respect_robots_txt,
            }
            for w in websites
        ],
        "runs_count": len(runs),
        "open_issues": open_issues,
        "last_scan_at": runs[0].created_at.isoformat() if runs and runs[0].created_at else None,
    }


@router.get("/", response_model=List[dict])
def get_projects(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get all projects with their registered websites and run summaries."""
    projects = db.query(Project).order_by(Project.id.desc()).offset(skip).limit(limit).all()
    return [_serialize_project(p, db) for p in projects]


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_project(
    body: Optional[ProjectCreateBody] = None,
    name: Optional[str] = Query(None),
    description: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    """Create a new project (supports JSON body or query params) and optional initial website."""
    proj_name = body.name if body else name
    proj_desc = body.description if body else description
    if not proj_name or not proj_name.strip():
        raise UWTPException(ErrorCode.ERR_001, "Project name is required.", status_code=422)

    slug_base = _slugify(proj_name)
    slug = slug_base
    suffix = 1
    while db.query(Project).filter(Project.slug == slug).first():
        suffix += 1
        slug = f"{slug_base}-{suffix}"

    user_id = _get_default_user_id(db)
    proj = Project(
        name=proj_name.strip(),
        description=proj_desc,
        slug=slug,
        default_environment=body.default_environment if body else "production",
        created_by=user_id,
    )
    db.add(proj)
    db.commit()
    db.refresh(proj)

    if body and body.base_url:
        norm_url, host = validate_target_url(body.base_url, authorized=True, allow_private_targets=True)
        site = Website(
            project_id=proj.id,
            name=proj.name,
            base_url=norm_url,
            environment=proj.default_environment,
            allowed_domains=body.allowed_domains or [host],
        )
        db.add(site)
        db.commit()

    return _serialize_project(proj, db)


@router.get("/{project_id}", response_model=dict)
def get_project(project_id: int, db: Session = Depends(get_db)):
    proj = db.query(Project).filter(Project.id == project_id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found")
    return _serialize_project(proj, db)


@router.put("/{project_id}", response_model=dict)
def update_project(
    project_id: int,
    body: Optional[ProjectUpdateBody] = None,
    name: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    proj = db.query(Project).filter(Project.id == project_id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found")
    if body:
        if body.name is not None:
            proj.name = body.name
        if body.description is not None:
            proj.description = body.description
        if body.default_environment is not None:
            proj.default_environment = body.default_environment
        if body.is_active is not None:
            proj.is_active = body.is_active
    elif name:
        proj.name = name
    db.commit()
    db.refresh(proj)
    return _serialize_project(proj, db)


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(project_id: int, db: Session = Depends(get_db)):
    proj = db.query(Project).filter(Project.id == project_id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found")
    db.delete(proj)
    db.commit()
    return None


@router.post("/{project_id}/websites", status_code=status.HTTP_201_CREATED)
def add_website(project_id: int, body: WebsiteCreateBody, db: Session = Depends(get_db)):
    proj = db.query(Project).filter(Project.id == project_id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found")
    norm_url, host = validate_target_url(body.base_url, authorized=True, allow_private_targets=True)
    site = Website(
        project_id=proj.id,
        name=body.name,
        base_url=norm_url,
        description=body.description,
        environment=body.environment,
        allowed_domains=body.allowed_domains or [host],
        respect_robots_txt=body.respect_robots_txt,
        allow_authentication=body.allow_authentication,
    )
    db.add(site)
    db.commit()
    db.refresh(site)
    return {
        "id": site.id,
        "project_id": site.project_id,
        "name": site.name,
        "base_url": site.base_url,
        "environment": site.environment,
        "allowed_domains": site.allowed_domains,
    }
