# Universal Website Testing Platform - Technical Documentation

## Table of Contents
1. Architecture Overview
2. Database Schema
3. API Endpoints
4. Test Catalogue
5. Worker Architecture
6. Security Model
7. Performance Considerations
8. Integration Guide

---

## 1. Architecture Overview

### 1.1 Technology Stack

| Layer | Technology | Version |
|-------|------------|---------|
| Frontend | Next.js | 15.x |
| Backend | FastAPI | 0.115+ |
| Database | PostgreSQL/Neon | 16.x |
| Queue | Redis/Celery | 7.x/5.x |
| Workers | Docker/Podman | Latest |
| Authentication | JWT/OAuth2 | - |
| Charts | Recharts/ECharts | Latest |

### 1.2 System Components

#### Frontend (apps/web)
- Next.js application with App Router
- Tailwind CSS for styling
- React Server Components (RSC)
- Server-Side Rendering (SSR)

#### Backend API (apps/api)
- FastAPI RESTful endpoints
- SQLAlchemy ORM
- Pydantic validation
- OpenAPI documentation

#### Worker Layer (workers/)
- Browser worker (Playwright)
- Lighthouse worker
- Security worker (OWASP ZAP)
- Performance worker (k6)
- SEO worker (Crawler)

#### Database Models
- User management
- Project & website inventory
- Test definitions
- Test runs & executions
- Findings & evidence

### 1.3 Data Flow

```
User Request
     │
     ▼
┌──────────────────────────────────┐
│  Next.js Frontend (React)      │
│  - Dashboard                     │
│  - Reports                       │
│  - Test Management               │
└─────────────────┬────────────────┘
                  │
                  ▼
┌──────────────────────────────────┐
│  FastAPI Backend                 │
│  - Authentication (JWT)           │
│  - Business Logic               │
│  - Queue Management (Redis)     │
└─────────────────┬────────────────┘
                  │
        ┌─────────┼─────────┐
        ▼         ▼         ▼
   ┌───────┐  ┌───────┐  ┌───────┐
   │Workers│  │Workers│  │Workers│
   │Browser│  │Lighthouse│ │Security│
   └───────┘  └───────┘  └───────┘
        │         │         │
        └─────────┼─────────┘
                  ▼
┌──────────────────────────────────┐
│  PostgreSQL (Neon)               │
│  - User data                     │
│  - Test definitions              │
│  - Results                       │
│  - Evidence references           │
└──────────────────────────────────┘
```

---

## 2. Database Schema

### 2.1 User Model
```sql
user:
  id: integer (PK)
  email: string (unique)
  hashed_password: string
  full_name: string
  is_active: boolean
  role: enum (admin, qa_engineer, developer, viewer)
  created_at: timestamp
```

### 2.2 Project Model
```sql
project:
  id: integer (PK)
  name: string
  slug: string (unique)
  description: text
  environment: enum (dev, staging, prod)
  retention_days: integer
  is_active: boolean
  created_by: integer (FK: user.id)
  created_at: timestamp
```

### 2.3 Website Model
```sql
website:
  id: integer (PK)
  project_id: integer (FK: project.id)
  name: string
  base_url: string
  environment: string
  allowed_domains: json
  scan_timeout: integer
  is_active: boolean
```

### 2.4 Test Models
```sql
test_definition:
  id: integer (PK)
  checklist_number: integer (unique)
  name: string
  category: enum
  priority: enum (critical, high, medium, low)
  mode: enum (automated, tool_assisted, manual)
  adapter_type: string

test_run:
  id: string (UUID)
  project_id: integer
  website_id: integer
  target_url: string
  status: enum
  started_at: timestamp
  completed_at: timestamp

test_execution:
  id: integer (PK)
  run_id: string (FK: test_run.id)
  test_definition_id: integer
  status: enum
  started_at: timestamp
  completed_at: timestamp
  duration_seconds: integer
```

### 2.5 Finding Model
```sql
finding:
  id: integer (PK)
  execution_id: integer (FK: test_execution.id)
  title: string
  description: text
  severity: enum (critical, high, medium, low, informational)
  affected_url: string
  evidence_paths: json
  status: enum (open, resolved, false_positive)
  created_at: timestamp
```

---

## 3. API Endpoints

### 3.1 Public Endpoints
```
GET /health              - Health check
GET /                  - API info
```

### 3.2 Authentication
```
POST /api/v1/auth/login  - Login with email/password
POST /api/v1/auth/register - Register new user
POST /api/v1/auth/refresh - Refresh JWT token
GET /api/v1/auth/me      - Get current user
```

### 3.3 Projects
```
GET    /api/v1/projects           - List projects
POST   /api/v1/projects           - Create project
GET    /api/v1/projects/{id}      - Get project
PUT    /api/v1/projects/{id}      - Update project
DELETE /api/v1/projects/{id}      - Delete project
```

### 3.4 Websites
```
GET    /api/v1/websites           - List websites
POST   /api/v1/websites           - Add website
GET    /api/v1/websites/{id}      - Get website
POST   /api/v1/websites/{id}/discover - Discover pages
```

### 3.5 Tests
```
GET    /api/v1/tests/definitions  - List test definitions
GET    /api/v1/tests/profiles     - List test profiles
POST   /api/v1/tests/runs         - Create test run
GET    /api/v1/tests/runs/{id}    - Get test run
GET    /api/v1/tests/runs         - List runs
```

### 3.6 Findings
```
GET    /api/v1/findings           - List findings
GET    /api/v1/findings/{id}      - Get finding
PUT    /api/v1/findings/{id}      - Update (resolve, etc)
GET    /api/v1/findings/export    - Export findings
```

### 3.7 Reports
```
GET    /api/v1/reports/{run_id}   - Get report
GET    /api/v1/reports/{run_id}/html - HTML report
GET    /api/v1/reports/{run_id}/pdf  - PDF report
GET    /api/v1/reports/{run_id}/json - JSON data
```

---

## 4. Test Catalogue Reference

### 4.1 Functional Testing (Tests 1-14)
| ID | Test | Category | Priority | Mode |
|----|------|----------|----------|------|
| 1 | Functional testing | functional | high | automated |
| 2 | UI testing | functional | high | automated |
| 3 | E2E testing | functional | high | automated |
| 4 | Smoke testing | functional | medium | automated |
| 5 | Sanity testing | functional | medium | automated |
| 6 | Regression testing | functional | high | automated |
| 7 | Form validation | functional | high | automated |
| 8 | Navigation testing | functional | high | automated |
| 9 | Authentication | functional | high | automated |
| 10 | Authorization | security | high | automated |
| 11 | File upload | functional | high | automated |
| 12 | Search testing | functional | medium | automated |
| 13 | Payment testing | functional | high | manual |
| 14 | Error handling | reliability | medium | automated |

### 4.2 UI Testing (Tests 15-24)
| ID | Test | Category | Priority | Mode |
|----|------|----------|----------|------|
| 15 | Responsive testing | ui | high | automated |
| 16 | Cross-browser testing | ui | high | automated |
| 17 | Cross-device testing | ui | medium | automated |
| 18 | Visual regression | ui | medium | automated |
| 19 | CSS validation | ui | low | automated |
| 20 | HTML validation | ui | medium | automated |
| 21 | Font rendering | ui | low | automated |
| 22 | Image testing | ui | medium | automated |
| 23 | Dark-mode testing | ui | low | automated |
| 24 | Browser console | ui | medium | automated |

### 4.3 Performance Testing (Tests 25-34)
| ID | Test | Category | Priority | Mode | Tool |
|----|------|----------|----------|------|
| 25 | Page-load testing | performance | high | automated | Lighthouse |
| 26 | Core Web Vitals | performance | high | automated | Lighthouse |
| 27 | Load testing | performance | high | tool_assisted | k6 |
| 28 | Stress testing | performance | high | tool_assisted | k6 |
| 29 | Spike testing | performance | high | tool_assisted | k6 |
| 30 | Endurance testing | performance | high | tool_assisted | k6 |
| 31 | API performance | performance | medium | tool_assisted | k6 |
| 32 | Database performance | performance | high | tool_assisted | pgbench |
| 33 | Resource optimization | performance | medium | automated | Lighthouse |
| 34 | Network performance | performance | medium | automated | Browser DevTools |

---

## 5. Worker Architecture

### 5.1 Browser Worker (Playwright)
```yaml
# Dockerfile structure
FROM mcr.microsoft.com/playwright:v1.47.0-jammy

# Installed packages
- Node.js
- Playwright browsers (Chromium, Firefox, WebKit)
- axe-core
- Custom test scripts

# Resource limits
cpu: 2
memory: 4GB
timeout: 600s
```

### 5.2 Lighthouse Worker
```yaml
# Docker command
docker run --rm \
  -v $PWD/input:/input \
  -v $PWD/output:/output \
  lighthouse-worker:latest \
  --input=/input/url.txt \
  --output=/output/report.json
```

### 5.3 Security Worker (OWASP ZAP)
```yaml
# Active scan configuration
scanPolicy: "default"
scanLevel: "safe"  # or "full" for authenticated
apiPort: 8080
timeout: 1800s
```

---

## 6. Security Model

### 6.1 Authentication Flow
1. User submits credentials
2. Password verified with bcrypt
3. JWT token issued (15 min + refresh)
4. Token includes user roles and permissions
5. API validates token on each request

### 6.2 Authorization Rules
```python
# Role hierarchy
ADMIN > OWNER > QA_ENGINEER > DEVELOPER > VIEWER

# Permission matrix
def check_permission(user_role, resource, action):
    permissions = {
        'admin': ['*'],
        'owner': ['project:*', 'test:*', 'report:*'],
        'qa_engineer': ['project:self', 'test:*', 'report:own'],
        'developer': ['test:self', 'finding:*'],
        'viewer': ['test:read', 'report:read']
    }
    # ... implementation
```

### 6.3 Data Protection
- All secrets encrypted at rest
- HTTPS enforced (TLS 1.3)
- CORS configured appropriately
- Rate limiting on all endpoints
- Input validation with Pydantic

---

## 7. Performance Considerations

### 7.1 Caching Strategy
- **Redis**: Queue management, session caching
- **CDN**: Static assets, reports
- **Browser**: SSG + ISR for dashboard

### 7.2 Database Optimization
- Connection pooling with Neon
- Indexed columns for common queries
- Read replicas for reporting
- Archive old test runs

### 7.3 Worker Scaling
- Auto-scale based on queue depth
- Resource limits per worker
- Health checks and restart policies

---

## 8. Integration Guide

### 8.1 CI/CD Integration
```yaml
# GitHub Actions example
name: Test Website
on:
  schedule:
    - cron: '0 2 * * *'  # Daily at 2 AM

jobs:
  scan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: |
          npm install -g uwtp-cli
          uwtp test run https://your-site.com --profile quick
          uwtp report export --format html > report.html
```

### 8.2 Webhook Payload Example
```json
{
  "event": "test.run.completed",
  "timestamp": "2024-01-15T10:00:00Z",
  "data": {
    "run_id": "uuid-123",
    "status": "completed",
    "pass_rate": 87,
    "findings_count": 5
  }
}
```

### 8.3 Custom Tool Adapter
Define new adapter in `/workers/new-tool/`:

```python
# worker.py
class NewToolAdapter:
    def __init__(self, config):
        self.config = config
    
    def run(self, target_url):
        # Implement test logic
        return TestResult(...)
    
    def validate_output(self, output):
        # Validate tool output
        return normalized_result
```

---

## Appendix: Environment Configuration

### Required Environment Variables
```
# Database
DATABASE_URL=postgresql://user:pass@host:5432/db

# Security
SECRET_KEY=<32-char-secret>
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Redis
REDIS_URL=redis://localhost:6379/0

# Workers
MAX_WORKERS=4
WORKER_TIMEOUT=600

# Logging
LOG_LEVEL=INFO
```

### Optional Configuration
```
# Monitoring
PROMETHEUS_ENABLED=true
GRAFANA_URL=https://grafana.example.com

# Storage
S3_ENDPOINT=https://s3.example.com
S3_BUCKET=uwtp-evidence

# Notifications
SLACK_WEBHOOK=https://hooks.slack.com/services/...
```