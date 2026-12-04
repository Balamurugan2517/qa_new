"""Database seeding for 73 test definitions, 10 audit profiles, and default workspace."""
import json
from pathlib import Path
from sqlalchemy.orm import Session

from app.db.session import SessionLocal, init_db
from app.models.user import User
from app.models.project import Project
from app.models.website import Website
from app.models.test import (
    TestDefinition,
    TestCategory,
    ExecutionMode,
    TestProfile,
)


def _resolve_enum(enum_cls, raw_value: str):
    if isinstance(raw_value, enum_cls):
        return raw_value
    val = str(raw_value).strip()
    for member in enum_cls:
        if member.value.lower() == val.lower() or member.name.lower() == val.lower():
            return member
    return enum_cls(val)


def _catalogue_path() -> Path:
    here = Path(__file__).resolve()
    app_dir = here.parents[1]  # .../apps/api/app
    candidates = [
        app_dir / "data" / "catalogue.json",
        here.parent / "catalogue.json",
        app_dir.parent / "data" / "catalogue.json",
    ]
    # Monorepo fallback if running inside full repo tree
    if len(here.parents) > 4:
        candidates.append(
            here.parents[4] / "packages" / "test-catalogue" / "catalogue.json"
        )

    for candidate in candidates:
        if candidate.exists():
            return candidate

    raise FileNotFoundError(
        f"catalogue.json not found in any expected location: {[str(c) for c in candidates]}"
    )


def seed_database() -> None:
    """Initialize tables and seed baseline data idempotently."""
    init_db()
    db: Session = SessionLocal()
    try:
        # 1. Default admin user
        admin = db.query(User).filter(User.email == "admin@uwtp.local").first()
        if not admin:
            admin = User(
                email="admin@uwtp.local",
                full_name="UWTP Administrator",
                role="admin",
                is_active=True,
                is_superuser=True,
            )
            db.add(admin)
            db.commit()
            db.refresh(admin)

        # 2. Seed all 73 TestDefinitions
        cat_file = _catalogue_path()
        items = json.loads(cat_file.read_text(encoding="utf-8"))
        existing_by_num = {
            td.checklist_number: td for td in db.query(TestDefinition).all()
        }

        for item in items:
            num = item["checklist_number"]
            category_enum = _resolve_enum(TestCategory, item["category"])
            mode_enum = _resolve_enum(ExecutionMode, item["mode"])
            safety_meta = {
                "code": item["code"],
                "access_mode": item["access_mode"],
                "execution_class": item["execution_class"],
                "requires_approval": item["requires_approval"],
            }
            prereq_json = json.dumps(item.get("prerequisites", []))

            if num in existing_by_num:
                td = existing_by_num[num]
                td.name = item["name"]
                td.description = item["description"]
                td.category = category_enum
                td.priority = item["priority"]
                td.mode = mode_enum
                td.default_timeout = item["default_timeout"]
                td.requires_auth = item["requires_auth"]
                td.risk_level = item["risk_level"]
                td.adapter_type = item["adapter_type"]
                td.tool_name = item["tool_name"]
                td.prerequisites = prereq_json
                td.safety_constraints = safety_meta
            else:
                td = TestDefinition(
                    checklist_number=num,
                    name=item["name"],
                    description=item["description"],
                    category=category_enum,
                    priority=item["priority"],
                    mode=mode_enum,
                    default_timeout=item["default_timeout"],
                    requires_auth=item["requires_auth"],
                    risk_level=item["risk_level"],
                    adapter_type=item["adapter_type"],
                    tool_name=item["tool_name"],
                    tool_version_required="1.0.0",
                    prerequisites=prereq_json,
                    safety_constraints=safety_meta,
                    is_enabled=True,
                )
                db.add(td)
        db.commit()

        # Map checklist_number -> TestDefinition.id
        num_to_id = {
            td.checklist_number: td.id for td in db.query(TestDefinition).all()
        }

        # 3. Seed 10 Predefined Test Profiles (from plan Section 4.4)
        profiles_spec = [
            {
                "name": "Quick Public Audit",
                "description": "Availability, links, TLS, basic SEO, performance and accessibility",
                "risk_policy": "minimal",
                "require_approval": False,
                "checklist_nums": [4, 8, 25, 42, 43, 47, 48, 49, 50, 51, 57, 67, 71, 72, 73],
            },
            {
                "name": "Full Public Website Audit",
                "description": "All applicable public URL tests across functional, UI, performance, passive security, SEO, accessibility and reliability",
                "risk_policy": "normal",
                "require_approval": False,
                "checklist_nums": [
                    1, 2, 4, 5, 7, 8, 12, 14,
                    15, 16, 17, 19, 20, 21, 22, 23, 24,
                    25, 26, 33, 34,
                    39, 42, 43,
                    47, 48, 49, 50, 51, 52, 53, 54, 55, 56,
                    57, 58, 59, 60, 61, 62, 63,
                    64, 65, 66, 67, 68, 71, 72, 73,
                ],
            },
            {
                "name": "Web Application QA",
                "description": "Functional, forms, authentication, navigation, browser compatibility and regression",
                "risk_policy": "normal",
                "require_approval": False,
                "checklist_nums": [1, 2, 3, 4, 6, 7, 8, 9, 10, 12, 14, 15, 16, 24],
            },
            {
                "name": "E-commerce Audit",
                "description": "Product pages, cart, checkout sandbox, forms, payment test mode and performance",
                "risk_policy": "normal",
                "require_approval": True,
                "checklist_nums": [1, 2, 3, 7, 8, 9, 12, 13, 15, 22, 25, 26, 42, 43, 48, 51, 57, 67],
            },
            {
                "name": "LMS / Education Audit",
                "description": "Public pages, registration, login, student/parent workflows, role access and file uploads",
                "risk_policy": "normal",
                "require_approval": False,
                "checklist_nums": [1, 2, 3, 7, 8, 9, 10, 11, 14, 15, 25, 42, 57, 62, 63, 67],
            },
            {
                "name": "Performance Audit",
                "description": "Lighthouse, Core Web Vitals, resource optimisation and authorised k6 load tests",
                "risk_policy": "normal",
                "require_approval": True,
                "checklist_nums": [25, 26, 27, 28, 29, 30, 31, 33, 34],
            },
            {
                "name": "Security Audit",
                "description": "Passive checks by default; active DAST only after explicit authorisation",
                "risk_policy": "aggressive",
                "require_approval": True,
                "checklist_nums": [35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46],
            },
            {
                "name": "SEO Audit",
                "description": "Crawl, metadata, links, sitemap, robots.txt, canonical URLs and structured data",
                "risk_policy": "minimal",
                "require_approval": False,
                "checklist_nums": [47, 48, 49, 50, 51, 52, 53, 54, 55, 56],
            },
            {
                "name": "Accessibility Audit",
                "description": "axe-core, keyboard checks, colour contrast, ARIA and screen-reader test guidance",
                "risk_policy": "minimal",
                "require_approval": False,
                "checklist_nums": [57, 58, 59, 60, 61, 62, 63],
            },
            {
                "name": "Source and Dependency Audit",
                "description": "SAST, dependency vulnerabilities and secrets scanning when repository access exists",
                "risk_policy": "normal",
                "require_approval": False,
                "checklist_nums": [44, 45, 69, 70],
            },
        ]

        existing_profiles = {p.name: p for p in db.query(TestProfile).all()}
        for spec in profiles_spec:
            t_ids = [num_to_id[n] for n in spec["checklist_nums"] if n in num_to_id]
            if spec["name"] in existing_profiles:
                p = existing_profiles[spec["name"]]
                p.description = spec["description"]
                p.risk_policy = spec["risk_policy"]
                p.require_approval = spec["require_approval"]
                p.test_ids = t_ids
            else:
                p = TestProfile(
                    name=spec["name"],
                    description=spec["description"],
                    profile_type="predefined",
                    risk_policy=spec["risk_policy"],
                    require_approval=spec["require_approval"],
                    test_ids=t_ids,
                    is_active=True,
                )
                db.add(p)
        db.commit()

        # 4. Seed default sample project & website if empty
        if db.query(Project).count() == 0:
            proj = Project(
                name="Example Public Website",
                description="Baseline project for public URL quality, SEO, TLS, and accessibility audits.",
                slug="example-public-website",
                default_environment="production",
                created_by=admin.id,
            )
            db.add(proj)
            db.commit()
            db.refresh(proj)

            site = Website(
                project_id=proj.id,
                base_url="https://example.com",
                name="Example.com",
                description="IANA reserved example domain for baseline verification",
                environment="production",
                allowed_domains=["example.com", "www.example.com"],
                respect_robots_txt=True,
            )
            db.add(site)
            db.commit()
    finally:
        db.close()