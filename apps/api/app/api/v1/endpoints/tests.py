"""Tests, Test Runs, Findings, Dashboard, and Report Export API endpoints."""
from datetime import datetime, timezone
import json
from typing import List, Optional
import uuid

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, Response, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.errors import ErrorCode, UWTPException
from app.db.session import get_db
from app.models.finding import Finding, FindingSeverity, FindingStatus
from app.models.project import Project
from app.models.run import RunStatus, TestRun
from app.models.test import TestCategory, TestDefinition, TestExecution, TestProfile
from app.models.user import User
from app.models.website import Website
from app.testing.orchestrator import execute_test_run
from app.testing.reporter import (
    build_report_payload,
    render_csv_findings,
    render_html_report,
    render_markdown_report,
    render_pdf_report,
)
from app.testing.safety import validate_target_url

router = APIRouter()


class CreateRunBody(BaseModel):
    target_url: Optional[str] = None
    website_id: Optional[int] = None
    project_id: Optional[int] = None
    profile_id: Optional[int] = None
    test_ids: Optional[List[int]] = None
    environment: str = "production"
    authorized: bool = True
    approved: bool = False
    allow_private_targets: bool = False
    run_sync: bool = False


class FindingUpdateBody(BaseModel):
    status: Optional[str] = None
    notes: Optional[str] = None


def _get_default_user_id(db: Session) -> int:
    user = db.query(User).first()
    if not user:
        user = User(email="admin@uwtp.local", full_name="UWTP Administrator", role="admin", is_active=True)
        db.add(user)
        db.commit()
        db.refresh(user)
    return user.id


def _serialize_definition(td: TestDefinition) -> dict:
    meta = td.safety_constraints or {}
    try:
        prereqs = json.loads(td.prerequisites) if td.prerequisites else []
    except Exception:
        prereqs = [td.prerequisites] if td.prerequisites else []
    return {
        "id": td.id,
        "checklist_number": td.checklist_number,
        "code": meta.get("code", f"UWTP-{td.checklist_number:03d}"),
        "name": td.name,
        "description": td.description,
        "category": td.category.value if hasattr(td.category, "value") else str(td.category),
        "priority": td.priority,
        "mode": td.mode.value if hasattr(td.mode, "value") else str(td.mode),
        "access_mode": meta.get("access_mode", "public_url"),
        "execution_class": meta.get("execution_class", "automated"),
        "requires_auth": td.requires_auth,
        "requires_approval": meta.get("requires_approval", False),
        "risk_level": td.risk_level,
        "adapter_type": td.adapter_type,
        "tool_name": td.tool_name,
        "default_timeout": td.default_timeout,
        "prerequisites": prereqs,
        "is_enabled": td.is_enabled,
    }


def _serialize_run(run: TestRun, include_details: bool = False, db: Optional[Session] = None) -> dict:
    executed = run.passed_count + run.failed_count
    pass_rate = round((run.passed_count / executed) * 100, 1) if executed > 0 else 0.0
    data = {
        "id": run.id,
        "project_id": run.project_id,
        "website_id": run.website_id,
        "profile_id": run.profile_id,
        "target_url": run.target_url,
        "environment": run.environment,
        "status": run.status.value if hasattr(run.status, "value") else str(run.status),
        "progress_percent": run.progress_percent,
        "tests_completed": run.tests_completed,
        "total_tests": run.total_tests,
        "passed_count": run.passed_count,
        "failed_count": run.failed_count,
        "blocked_count": run.blocked_count,
        "skipped_count": run.skipped_count,
        "inconclusive_count": run.inconclusive_count,
        "executed_count": executed,
        "pass_rate_percent": pass_rate,
        "duration_seconds": run.duration_seconds,
        "approval_required": run.approval_required,
        "created_at": run.created_at.isoformat() if run.created_at else None,
        "started_at": run.started_at.isoformat() if run.started_at else None,
        "completed_at": run.completed_at.isoformat() if run.completed_at else None,
    }
    if include_details and db is not None:
        execs = (
            db.query(TestExecution)
            .filter(TestExecution.run_id == run.id)
            .order_by(TestExecution.execution_order)
            .all()
        )
        findings = db.query(Finding).filter(Finding.run_id == run.id).order_by(Finding.id).all()
        data["executions"] = [
            {
                "id": ex.id,
                "test_definition_id": ex.test_definition_id,
                "checklist_number": ex.test_definition.checklist_number if ex.test_definition else None,
                "test_name": ex.test_definition.name if ex.test_definition else f"Test #{ex.test_definition_id}",
                "category": ex.test_definition.category.value if ex.test_definition else "",
                "status": ex.status.value if hasattr(ex.status, "value") else str(ex.status),
                "passed": ex.passed,
                "score": ex.score,
                "tool_version": ex.tool_version,
                "worker_id": ex.worker_id,
                "duration_seconds": ex.duration_seconds,
                "output_data": ex.output_data,
                "error_message": ex.error_message,
            }
            for ex in execs
        ]
        data["findings"] = [
            {
                "id": f.id,
                "title": f.title,
                "description": f.description,
                "severity": f.severity.value if hasattr(f.severity, "value") else str(f.severity),
                "status": f.status.value if hasattr(f.status, "value") else str(f.status),
                "affected_url": f.affected_url,
                "recommended_fix": f.recommended_fix,
                "first_detected_at": f.first_detected_at.isoformat() if f.first_detected_at else None,
            }
            for f in findings
        ]
    return data


@router.get("/dashboard/summary", response_model=dict)
def get_dashboard_summary(db: Session = Depends(get_db)):
    """Aggregate KPIs, severity breakdown, and recent runs for the Dashboard."""
    projects_count = db.query(Project).count()
    websites_count = db.query(Website).count()
    definitions_count = db.query(TestDefinition).count()
    runs = db.query(TestRun).order_by(TestRun.created_at.desc()).limit(10).all()
    total_runs = db.query(TestRun).count()
    open_findings = db.query(Finding).filter(Finding.status == FindingStatus.OPEN).all()

    severity_counts = {s.value: 0 for s in FindingSeverity}
    for f in open_findings:
        sev = f.severity.value if hasattr(f.severity, "value") else str(f.severity)
        severity_counts[sev] = severity_counts.get(sev, 0) + 1

    total_passed = sum(r.passed_count for r in runs)
    total_failed = sum(r.failed_count for r in runs)
    total_executed = total_passed + total_failed
    avg_pass_rate = round((total_passed / total_executed) * 100, 1) if total_executed > 0 else 0.0

    return {
        "projects_count": projects_count,
        "websites_count": websites_count,
        "total_tests_catalogued": definitions_count,
        "total_runs": total_runs,
        "open_issues": len(open_findings),
        "avg_pass_rate_percent": avg_pass_rate,
        "severity_breakdown": severity_counts,
        "recent_runs": [_serialize_run(r) for r in runs],
    }


@router.get("/definitions", response_model=List[dict])
def get_test_definitions(
    category: Optional[str] = Query(None),
    access_mode: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    enabled: bool = True,
    db: Session = Depends(get_db),
):
    """Get all 73 test definitions, optionally filtered by category, access_mode, or search."""
    q = db.query(TestDefinition).filter(TestDefinition.is_enabled == enabled)
    if category and category != "all":
        try:
            q = q.filter(TestDefinition.category == TestCategory(category.lower()))
        except ValueError:
            return []
    defs = q.order_by(TestDefinition.checklist_number).all()
    results = [_serialize_definition(td) for td in defs]

    if access_mode and access_mode != "all":
        results = [r for r in results if r["access_mode"] == access_mode]
    if search:
        s = search.lower().strip()
        results = [
            r for r in results
            if s in r["name"].lower()
            or s in (r["description"] or "").lower()
            or s in r["code"].lower()
            or s in (r["tool_name"] or "").lower()
        ]
    return results


@router.get("/profiles", response_model=List[dict])
def get_test_profiles(db: Session = Depends(get_db)):
    """Get all predefined and custom test profiles."""
    profiles = db.query(TestProfile).filter(TestProfile.is_active == True).order_by(TestProfile.id).all()
    return [
        {
            "id": p.id,
            "name": p.name,
            "description": p.description,
            "profile_type": p.profile_type,
            "risk_policy": p.risk_policy,
            "require_approval": p.require_approval,
            "test_ids": p.test_ids or [],
            "coverage": len(p.test_ids or []),
        }
        for p in profiles
    ]


@router.post("/runs", status_code=status.HTTP_201_CREATED)
def create_test_run(
    background_tasks: BackgroundTasks,
    body: Optional[CreateRunBody] = None,
    website_id: Optional[int] = Query(None),
    profile_id: Optional[int] = Query(None),
    target_url: Optional[str] = Query(None),
    run_sync: bool = Query(False),
    db: Session = Depends(get_db),
):
    """Validate target safety, create a TestRun, and launch execution."""
    w_id = body.website_id if body else website_id
    p_id = body.profile_id if body else profile_id
    raw_url = (body.target_url if body else target_url) or ""
    authorized = body.authorized if body else True
    approved = body.approved if body else False
    allow_private = body.allow_private_targets if body else False
    sync_mode = body.run_sync if body else run_sync
    env = body.environment if body else "production"
    selected_ids = body.test_ids if body else None

    website = None
    if w_id:
        website = db.query(Website).filter(Website.id == w_id).first()
        if not website:
            raise HTTPException(status_code=404, detail="Website not found")
        raw_url = raw_url or website.base_url

    if not raw_url:
        raise UWTPException(ErrorCode.ERR_001, "Either target_url or website_id is required.", status_code=422)

    allowed_domains = website.allowed_domains if website else None
    norm_url, host = validate_target_url(
        raw_url,
        allowed_domains=allowed_domains,
        authorized=authorized,
        allow_private_targets=allow_private,
    )

    user_id = _get_default_user_id(db)

    # Ensure a Website & Project exist for ad-hoc Quick Scans
    if not website:
        proj_id = body.project_id if body else None
        proj = db.query(Project).filter(Project.id == proj_id).first() if proj_id else db.query(Project).first()
        if not proj:
            proj = Project(
                name="Quick Scans",
                description="Auto-created workspace for ad-hoc website scans",
                slug=f"quick-scans-{uuid.uuid4().hex[:6]}",
                created_by=user_id,
            )
            db.add(proj)
            db.commit()
            db.refresh(proj)

        website = db.query(Website).filter(Website.base_url == norm_url, Website.project_id == proj.id).first()
        if not website:
            website = Website(
                project_id=proj.id,
                base_url=norm_url,
                name=host,
                environment=env,
                allowed_domains=[host],
            )
            db.add(website)
            db.commit()
            db.refresh(website)

    # Default to Quick Public Audit profile if neither profile_id nor test_ids supplied
    if not p_id and not selected_ids:
        quick = db.query(TestProfile).filter(TestProfile.name == "Quick Public Audit").first()
        if quick:
            p_id = quick.id

    run = TestRun(
        id=str(uuid.uuid4()),
        project_id=website.project_id,
        website_id=website.id,
        profile_id=p_id,
        target_url=norm_url,
        environment=env,
        status=RunStatus.QUEUED,
        approval_required=not approved,
        approved_by=user_id if approved else None,
        approved_at=datetime.now(timezone.utc) if approved else None,
        created_by=user_id,
    )
    db.add(run)
    db.commit()
    db.refresh(run)

    run_id = run.id
    if sync_mode:
        execute_test_run(run_id, test_definition_ids=selected_ids, approved=approved)
        run = db.query(TestRun).filter(TestRun.id == run_id).first()
    else:
        background_tasks.add_task(execute_test_run, run_id, selected_ids, approved)

    return _serialize_run(run, include_details=sync_mode, db=db if sync_mode else None)


@router.get("/runs", response_model=List[dict])
def list_test_runs(
    skip: int = 0,
    limit: int = 50,
    status_filter: Optional[str] = Query(None, alias="status"),
    db: Session = Depends(get_db),
):
    q = db.query(TestRun).order_by(TestRun.created_at.desc())
    if status_filter:
        try:
            q = q.filter(TestRun.status == RunStatus(status_filter.lower()))
        except ValueError:
            return []
    runs = q.offset(skip).limit(limit).all()
    return [_serialize_run(r) for r in runs]


@router.get("/runs/{run_id}", response_model=dict)
def get_test_run(run_id: str, db: Session = Depends(get_db)):
    run = db.query(TestRun).filter(TestRun.id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Test run not found")
    return _serialize_run(run, include_details=True, db=db)


@router.post("/runs/{run_id}/cancel", response_model=dict)
def cancel_test_run(run_id: str, db: Session = Depends(get_db)):
    run = db.query(TestRun).filter(TestRun.id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Test run not found")
    run.status = RunStatus.CANCELLED
    run.cancelled_at = datetime.now(timezone.utc)
    run.cancellation_reason = "Cancelled by user (Emergency Stop)"
    db.commit()
    db.refresh(run)
    return _serialize_run(run)


@router.get("/runs/{run_id}/compare/{other_run_id}", response_model=dict)
def compare_test_runs(run_id: str, other_run_id: str, db: Session = Depends(get_db)):
    """Compare two test runs to highlight regressions and fixes."""
    r1 = db.query(TestRun).filter(TestRun.id == run_id).first()
    r2 = db.query(TestRun).filter(TestRun.id == other_run_id).first()
    if not r1 or not r2:
        raise HTTPException(status_code=404, detail="One or both test runs not found")

    ex1 = {e.test_definition_id: e for e in db.query(TestExecution).filter(TestExecution.run_id == r1.id).all()}
    ex2 = {e.test_definition_id: e for e in db.query(TestExecution).filter(TestExecution.run_id == r2.id).all()}
    all_ids = sorted(set(ex1.keys()) | set(ex2.keys()))
    diffs = []
    for tid in all_ids:
        s1 = ex1[tid].status.value if tid in ex1 else "not_run"
        s2 = ex2[tid].status.value if tid in ex2 else "not_run"
        if s1 != s2:
            td = db.query(TestDefinition).filter(TestDefinition.id == tid).first()
            diffs.append({
                "test_definition_id": tid,
                "test_name": td.name if td else f"Test #{tid}",
                "baseline_status": s1,
                "current_status": s2,
            })

    return {
        "baseline_run": _serialize_run(r1),
        "current_run": _serialize_run(r2),
        "changes": diffs,
    }


@router.get("/findings", response_model=List[dict])
def list_findings(
    severity: Optional[str] = Query(None),
    status_filter: Optional[str] = Query(None, alias="status"),
    run_id: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    q = db.query(Finding).order_by(Finding.id.desc())
    if run_id:
        q = q.filter(Finding.run_id == run_id)
    if severity and severity != "all":
        try:
            q = q.filter(Finding.severity == FindingSeverity(severity.lower()))
        except ValueError:
            return []
    if status_filter and status_filter != "all":
        try:
            q = q.filter(Finding.status == FindingStatus(status_filter.lower()))
        except ValueError:
            return []
    findings = q.limit(200).all()
    return [
        {
            "id": f.id,
            "run_id": f.run_id,
            "test_definition_id": f.test_definition_id,
            "title": f.title,
            "description": f.description,
            "severity": f.severity.value if hasattr(f.severity, "value") else str(f.severity),
            "status": f.status.value if hasattr(f.status, "value") else str(f.status),
            "affected_url": f.affected_url,
            "recommended_fix": f.recommended_fix,
            "notes": f.notes,
            "first_detected_at": f.first_detected_at.isoformat() if f.first_detected_at else None,
        }
        for f in findings
    ]


@router.patch("/findings/{finding_id}", response_model=dict)
def update_finding(finding_id: int, body: FindingUpdateBody, db: Session = Depends(get_db)):
    f = db.query(Finding).filter(Finding.id == finding_id).first()
    if not f:
        raise HTTPException(status_code=404, detail="Finding not found")
    if body.status:
        try:
            f.status = FindingStatus(body.status.lower())
            if f.status == FindingStatus.RESOLVED:
                f.resolved_at = datetime.now(timezone.utc)
        except ValueError:
            raise UWTPException(ErrorCode.ERR_001, f"Invalid finding status: {body.status}", status_code=422)
    if body.notes is not None:
        f.notes = body.notes
    db.commit()
    db.refresh(f)
    return {
        "id": f.id,
        "status": f.status.value,
        "notes": f.notes,
    }


@router.get("/runs/{run_id}/report")
def export_run_report(
    run_id: str,
    format: str = Query("json", pattern="^(json|html|markdown|md|csv|pdf)$"),
    db: Session = Depends(get_db),
):
    """Export a test run report in JSON, HTML, Markdown, CSV, or PDF."""
    run = db.query(TestRun).filter(TestRun.id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Test run not found")
    executions = (
        db.query(TestExecution)
        .filter(TestExecution.run_id == run_id)
        .order_by(TestExecution.execution_order)
        .all()
    )
    findings = db.query(Finding).filter(Finding.run_id == run_id).order_by(Finding.id).all()
    payload = build_report_payload(run, executions, findings)

    fmt = format.lower()
    if fmt == "json":
        return payload
    if fmt in ("markdown", "md"):
        md = render_markdown_report(payload)
        return Response(
            content=md,
            media_type="text/markdown",
            headers={"Content-Disposition": f"attachment; filename=uwtp-report-{run_id[:8]}.md"},
        )
    if fmt == "html":
        html = render_html_report(payload)
        return Response(
            content=html,
            media_type="text/html",
            headers={"Content-Disposition": f"attachment; filename=uwtp-report-{run_id[:8]}.html"},
        )
    if fmt == "csv":
        csv_data = render_csv_findings(payload)
        return Response(
            content=csv_data,
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename=uwtp-findings-{run_id[:8]}.csv"},
        )
    if fmt == "pdf":
        pdf_bytes = render_pdf_report(payload)
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename=uwtp-report-{run_id[:8]}.pdf"},
        )
    raise HTTPException(status_code=400, detail="Unsupported format")
