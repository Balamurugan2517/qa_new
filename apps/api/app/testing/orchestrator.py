"""Test run orchestrator: plans, executes, and records test runs."""
from datetime import datetime, timezone
from typing import List, Optional
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.models.finding import Finding, FindingSeverity, FindingStatus
from app.models.run import RunStatus, TestRun
from app.models.test import TestDefinition, TestExecution, TestProfile, TestStatus
from app.testing.workers import collect_site_snapshot, execute_test_definition, redact_sensitive


def execute_test_run(
    run_id: str,
    test_definition_ids: Optional[List[int]] = None,
    approved: bool = False,
    has_credentials: bool = False,
    has_repo_access: bool = False,
) -> None:
    """Execute a queued TestRun and persist TestExecutions and Findings."""
    db: Session = SessionLocal()
    try:
        run = db.query(TestRun).filter(TestRun.id == run_id).first()
        if not run:
            return
        if run.status == RunStatus.CANCELLED:
            return

        run.status = RunStatus.RUNNING
        run.started_at = datetime.now(timezone.utc)
        run.progress_percent = 5
        db.commit()

        # Resolve test definitions
        if not test_definition_ids and run.profile_id:
            profile = db.query(TestProfile).filter(TestProfile.id == run.profile_id).first()
            if profile and profile.test_ids:
                test_definition_ids = list(profile.test_ids)

        if test_definition_ids:
            defs = (
                db.query(TestDefinition)
                .filter(TestDefinition.id.in_(test_definition_ids), TestDefinition.is_enabled == True)
                .order_by(TestDefinition.checklist_number)
                .all()
            )
        else:
            defs = (
                db.query(TestDefinition)
                .filter(TestDefinition.is_enabled == True)
                .order_by(TestDefinition.checklist_number)
                .all()
            )

        run.total_tests = len(defs)
        db.commit()

        # Collect single shared snapshot of target
        snap = collect_site_snapshot(run.target_url)

        passed = failed = blocked = skipped = inconclusive = 0
        completed = 0

        for idx, td in enumerate(defs, start=1):
            # Check for cancellation between tests
            db.refresh(run)
            if run.status == RunStatus.CANCELLED:
                break

            res = execute_test_definition(
                td,
                snap,
                approved=approved or bool(run.approved_by),
                has_credentials=has_credentials,
                has_repo_access=has_repo_access,
            )

            now = datetime.now(timezone.utc)
            te = TestExecution(
                run_id=run.id,
                test_definition_id=td.id,
                execution_order=idx,
                status=res.status,
                started_at=now,
                completed_at=now,
                duration_seconds=res.duration_seconds,
                tool_version=res.tool_version,
                worker_id=res.worker_id,
                passed=res.passed,
                score=res.score,
                output_data=res.output_data,
                error_message=redact_sensitive(res.error_message),
                evidence_paths=[],
            )
            db.add(te)
            db.flush()

            for f_data in res.findings:
                finding = Finding(
                    execution_id=te.id,
                    test_definition_id=td.id,
                    run_id=run.id,
                    title=f_data["title"],
                    description=redact_sensitive(f_data["description"]) or "",
                    severity=f_data.get("severity", FindingSeverity.MEDIUM),
                    confidence="high",
                    affected_url=f_data.get("affected_url", run.target_url),
                    recommended_fix=f_data.get("recommended_fix"),
                    status=FindingStatus.OPEN,
                    created_by=run.created_by,
                )
                db.add(finding)

            if res.status == TestStatus.PASSED:
                passed += 1
            elif res.status == TestStatus.FAILED:
                failed += 1
            elif res.status == TestStatus.BLOCKED:
                blocked += 1
            elif res.status == TestStatus.SKIPPED:
                skipped += 1
            else:
                inconclusive += 1

            completed += 1
            run.tests_completed = completed
            run.passed_count = passed
            run.failed_count = failed
            run.blocked_count = blocked
            run.skipped_count = skipped
            run.inconclusive_count = inconclusive
            run.progress_percent = int((completed / max(1, len(defs))) * 100)
            db.commit()

        db.refresh(run)
        if run.status != RunStatus.CANCELLED:
            run.status = RunStatus.COMPLETED
            run.completed_at = datetime.now(timezone.utc)
            if run.started_at:
                st = run.started_at.replace(tzinfo=timezone.utc) if run.started_at.tzinfo is None else run.started_at
                run.duration_seconds = max(1, int((run.completed_at - st).total_seconds()))
            run.progress_percent = 100
            db.commit()
    except Exception:
        run = db.query(TestRun).filter(TestRun.id == run_id).first()
        if run and run.status != RunStatus.CANCELLED:
            run.status = RunStatus.FAILED
            run.completed_at = datetime.now(timezone.utc)
            db.commit()
    finally:
        db.close()
