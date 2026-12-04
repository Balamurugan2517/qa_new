# Universal Website Testing Platform - Complete Documentation

## Table of Contents
1. [Project Overview](#1-project-overview)
2. [User Guide](#2-user-guide)
3. [Admin Guide](#3-admin-guide)
4. [Technical Documentation](#4-technical-documentation)
5. [Testing Guide](#5-testing-guide)
6. [Selected Tools Reference](#6-selected-tools-reference)
7. [Implementation Roadmap](#7-implementation-roadmap)

---

## 1. Project Overview

### What is UWTP?
The Universal Website Testing Platform (UWTP) is a comprehensive web-based platform designed to automate website testing and quality assurance.

### Key Features
- ✅ **Functional Testing** - Navigation, forms, search, authentication
- ✅ **UI/Responsive Testing** - Cross-browser, mobile, visual regression  
- ✅ **Performance Testing** - Lighthouse, Core Web Vitals, load testing
- ✅ **Security Testing** - OWASP ZAP, vulnerability scanning
- ✅ **SEO Testing** - Metadata, sitemaps, broken links
- ✅ **Accessibility Testing** - WCAG compliance, keyboard navigation
- ✅ **Reliability Testing** - HTTP status, uptime, cache behavior

### Architecture
```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Next.js UI    │───▶│  FastAPI Backend  │───▶│ PostgreSQL/Neon │
│  (Dashboard)    │    │   (Orchestrator) │    │     Database    │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │
                                ▼
       ┌────────────────────────────────────────────┐
       │        Test Execution Workers              │
       │  Playground │ Lighthouse │ ZAP │ k6 │ SEO│
       └────────────────────────────────────────────┘
```


---

## Content from README.md
---
# Universal Website Testing Platform (UWTP) - User Documentation

## Table of Contents
1. [Project Overview](#project-overview)
2. [How the Website Functions](#how-the-website-functions)
3. [How Testing is Carried Out](#how-testing-is-carried-out)
4. [User Guide](#user-guide)
5. [Admin Guide](#admin-guide)
6. [API Reference](#api-reference)
7. [Deployment Guide](#deployment-guide)
8. [Troubleshooting](#troubleshooting)
9. [FAQ](#faq)

---

## 1. Project Overview

### What is UWTP?
The Universal Website Testing Platform (UWTP) is a comprehensive web-based platform designed to automate website testing and quality assurance. It provides:
- Automated testing across 73 different test categories
- Modern dashboard interface with real-time results
- Comprehensive reporting with evidence collection
- Support for public websites and authenticated applications

### Key Features
- ✅ **Functional Testing** - Navigation, forms, search, authentication
- ✅ **UI/Responsive Testing** - Cross-browser, mobile, visual regression
- ✅ **Performance Testing** - Lighthouse, Core Web Vitals, load testing
- ✅ **Security Testing** - OWASP ZAP, vulnerability scanning
- ✅ **SEO Testing** - Metadata, sitemaps, broken links
- ✅ **Accessibility Testing** - WCAG compliance, keyboard navigation
- ✅ **Reliability Testing** - HTTP status, uptime, cache behavior

### Architecture
```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Next.js UI    │───▶│  FastAPI Backend  │───▶│ PostgreSQL/Neon │
│  (Dashboard)    │    │   (Orchestrator) │    │     Database    │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │
                                ▼
       ┌────────────────────────────────────────────┐
       │        Test Execution Workers              │
       │  Playground │ Lighthouse │ ZAP │ k6 │ SEO│
       └────────────────────────────────────────────┘
```

---

## 2. How the Website Functions

### 2.1 User Flow
1. User accesses the platform at `https://uwtp.vercel.app`
2. User logs in or creates an account
3. User creates a project and adds websites to test
4. User selects a test profile or custom tests
5. Platform executes tests asynchronously
6. User receives detailed results and reports

### 2.2 Core Components

#### Dashboard
- **Overview**: Shows project statistics, test counts, issues
- **Quick Actions**: New scan, profile selection
- **Recent Runs**: List of recent test executions

#### Projects
- Organize websites into projects
- Set environment configurations (dev/staging/prod)
- Manage test profiles and schedules

#### Test Catalogue
- 73 test types organized by category
- Each test has: ID, name, category, priority, mode
- Filter by functional, UI, performance, security, SEO, accessibility, reliability

#### Reports
- HTML/PDF/Markdown exports
- Findings with severity levels
- Evidence screenshots and traces
- Retest comparison

### 2.3 Test Execution Flow
```
User Request
     │
     ▼
[Test Orchestrator] ◀── Validates URL, scope, permissions
     │
     ▼
[Test Scheduler] ◀── Queues test for execution
     │
     ▼
[Test Workers] ◀── Executes tests in isolated containers
     │        │         │        │         │
     ▼        ▼         ▼        ▼         ▼
 Playwright  Lighthouse  OWASP     k6     SEO Crawler
     │
     ▼
[Results Aggregator] ◀── Normalizes outputs
     │
     ▼
[Database] ◀── Stores results, evidence
     │
     ▼
[Report Generator] ◀── Creates user-facing reports
```

---

## 3. How Testing is Carried Out

### 3.1 Test Types & Coverage

#### Functional Testing (Tests 1-14)
| Test | Description | Mode | Tool |
|------|-------------|------|------|
| Functional testing | Verify website features work | Automated | Playwright |
| UI testing | Buttons, menus, forms | Automated | Playwright |
| E2E testing | Complete user journeys | Automated | Playwright |
| Smoke testing | Critical functions | Automated | Playwright |
| Form validation | Required fields, errors | Automated | Playwright |

#### Performance Testing (Tests 25-34)
| Test | Description | Mode | Tool |
|------|-------------|------|------|
| Page-load testing | Navigation/loading behavior | Automated | Lighthouse |
| Core Web Vitals | LCP, INP, CLS metrics | Automated | Lighthouse |
| Load testing | Concurrent traffic | Tool-assisted | k6 |
| Resource optimization | JS, CSS, images | Automated | Lighthouse |

#### Security Testing (Tests 35-46)
| Test | Description | Mode | Tool |
|------|-------------|------|------|
| Vulnerability scanning | Common web weaknesses | Tool-assisted | OWASP ZAP |
| OWASP Top 10 | Risk assessment | Automated | OWASP ZAP |
| XSS testing | Script injection | Automated | OWASP ZAP |
| SSL/TLS testing | HTTPS configuration | Automated | testssl.sh |
| Dependency scanning | Known vulnerabilities | Tool-assisted | Trivy |

#### SEO Testing (Tests 47-56)
| Test | Description | Mode | Tool |
|------|-------------|------|------|
| Technical SEO | Crawlability, indexability | Automated | Internal crawler |
| Meta tag testing | Titles, descriptions | Automated | Internal crawler |
| Sitemap testing | XML sitemap validity | Automated | Internal crawler |

#### Accessibility Testing (Tests 57-63)
| Test | Description | Mode | Tool |
|------|-------------|------|------|
| WCAG compliance | Automated checks | Automated | axe-core |
| Keyboard navigation | Tab order, focus | Manual | Keyboard testing |
| Color contrast | Text/background contrast | Automated | axe-core |

### 3.2 Execution Modes

| Mode | Description | Example |
|------|-------------|---------|
| Automated | Runs automatically | HTTP status, metadata |
| Browser automated | Through Playwright | UI, forms, navigation |
| Tool-assisted | Invokes external tools | ZAP, Lighthouse, k6 |
| Authenticated | Requires login | Dashboard, checkout |
| Source/infrastructure | Requires code access | SAST, dependency scan |
| Manual-assisted | Human verification | Usability, screen reader |

### 3.3 Evidence Collection

Each test collects:
- Screenshots (full page, element level)
- Network traces
- Console logs
- Tool output (JSON, XML)
- Performance metrics
- Video recordings (optional)

---

## 4. User Guide

### 4.1 Getting Started

#### Login
1. Navigate to `https://uwtp.vercel.app`
2. Click "Sign In" or "Sign Up"
3. Enter credentials
4. Complete two-factor authentication (if enabled)

#### Dashboard Overview
The dashboard shows:
- **Stats Cards**: Projects, Tests, Issues, Coverage
- **Quick Actions**: New scan, profile selection
- **Recent Activity**: Latest test runs

### 4.2 Creating a Project

1. Click "New Project" button
2. Enter:
   - Project name
   - Description (optional)
   - Target URL
   - Environment (dev/staging/prod)
3. Set permissions and notifications
4. Click "Create"

### 4.3 Running a Test

#### Quick Scan
1. From dashboard, click "New Scan"
2. Enter website URL
3. Select "Quick Public Audit" profile
4. Click "Scan"

#### Custom Test
1. Go to Projects → [Project] → Run Test
2. Select test profile or individual tests
3. Configure test parameters
4. Click "Run Tests"

### 4.4 Viewing Results

#### Test Run Details
- **Status**: Pending, Running, Passed, Failed, Blocked
- **Progress**: Visual progress bar
- **Tests**: List of executed tests
- **Findings**: Issues discovered

#### Findings
Each finding includes:
- Title and description
- Severity (Critical, High, Medium, Low, Informational)
- Affected URL/component
- Evidence (screenshots, traces)
- Reproduction steps
- Recommended fix

### 4.5 Generating Reports

#### Export Options
- HTML report (interactive)
- PDF report (printable)
- Markdown (editable)
- CSV (data analysis)
- JSON (API integration)

#### Report Contents
- Executive summary
- Test coverage breakdown
- Findings by severity
- Performance metrics
- Recommendations

---

## 5. Admin Guide

### 5.1 User Management

#### Managing Users
1. Go to Admin → Users
2. View user list with roles
3. Edit user roles:
   - **Admin**: Full access
   - **QA Engineer**: Test management
   - **Developer**: Findings, evidence
   - **Viewer**: Read-only access

#### Setting Permissions
- Project-level permissions
- Test-level restrictions
- Role-based access control

### 5.2 System Configuration

#### Global Settings
- Default test profiles
- Retention policies
- Rate limits
- Webhook endpoints

#### Worker Configuration
- Container resource limits
- Concurrency settings
- Tool versions
- Network policies

### 5.3 Monitoring

#### Dashboard Metrics
- Worker utilization
- Queue depth
- Test success rate
- Average runtime

#### Alerts
- Failed tests threshold
- Worker crashes
- Database connectivity
- Resource exhaustion

### 5.4 Security Management

#### API Keys
- Generate and rotate keys
- Scope-based permissions
- Expiration dates

#### Secrets Management
- Store credentials securely
- Encrypt sensitive data
- Audit access

---

## 6. API Reference

### Authentication
```
POST /api/v1/auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "password123"
}

Response:
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer"
}
```

### Projects
```
GET /api/v1/projects
Authorization: Bearer <token>

POST /api/v1/projects
{
  "name": "My Project",
  "description": "Website testing project",
  "environment": "production"
}
```

### Tests
```
GET /api/v1/tests/definitions
GET /api/v1/tests/profiles
GET /api/v1/tests/categories

POST /api/v1/tests/runs
{
  "website_id": 1,
  "profile_id": 2,
  "target_url": "https://example.com",
  "environment": "production"
}
```

### Reports
```
GET /api/v1/reports/{run_id}
GET /api/v1/reports/{run_id}/export?type=pdf
```

---

## 7. Deployment Guide

### 7.1 Vercel Deployment

#### Prerequisites
- Vercel account
- Domain configured
- Environment variables set

#### Environment Variables
```
DATABASE_URL=postgresql://user:pass@host:5432/db
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_password
POSTGRES_DB=postgres
SECRET_KEY=your_secret_key
NEXT_PUBLIC_API_URL=https://api.uwtp.vercel.app/api/v1
```

#### Deployment Steps
1. Connect GitHub repository to Vercel
2. Configure environment variables
3. Deploy frontend and API separately
4. Set up custom domain

### 7.2 Docker Deployment

#### Build Images
```bash
docker build -t uwtp-web ./apps/web
docker build -t uwtp-api -f ./apps/api/Dockerfile .
```

#### Run with Docker Compose
```bash
docker-compose up -d
```

### 7.3 Neon PostgreSQL Setup

1. Create Neon project
2. Configure connection string
3. Set up database schema
4. Configure SSL/TLS

---

## 8. Troubleshooting

### Common Issues

#### Database Connection Failed
- Check DATABASE_URL environment variable
- Verify Neon connection settings
- Check firewall rules

#### Tests Not Running
- Check worker logs
- Verify Docker containers are running
- Check queue depth

#### Authentication Errors
- Verify SECRET_KEY is set
- Check token expiration
- Verify user credentials

#### Low Performance
- Check worker resource limits
- Optimize test configuration
- Consider scaling workers

### Logs Location
- Frontend: Vercel Logs
- Backend: stdout/stderr
- Workers: Docker logs
- Database: Neon dashboard

---

## 9. FAQ

### Q: Can I test internal websites?
A: Public URL tests are supported. For authenticated/internal testing, you need to configure access credentials.

### Q: How often do you update tests?
A: Tests are updated based on OWASP, Web.dev, and accessibility standards releases.

### Q: Can I use my own test tools?
A: Yes! The platform supports custom tool adapters through the plugin system.

### Q: Is my data secure?
A: All data is encrypted at rest and in transit. Credentials are never logged or exposed.

---

## License
This project is licensed under the MIT License - see the LICENSE file for details.

## Support
- Documentation: https://docs.uwtp.dev
- Issues: https://github.com/uwtp/platform/issues
- Email: support@uwtp.dev

## Content from USER-GUIDE.md
---
# Universal Website Testing Platform - User Guide

## Table of Contents
1. Getting Started
2. Creating Projects
3. Running Tests
4. Viewing Results
5. Generating Reports
6. Advanced Features

---

## 1. Getting Started

### 1.1 Login
1. Navigate to `https://uwtp.vercel.app`
2. Click "Sign In" on the top right
3. Enter your email and password
4. Complete two-factor authentication if enabled
5. You'll be redirected to your dashboard

### 1.2 Dashboard Overview

The dashboard is your central hub with four main sections:

**Top Navigation**
- Dashboard icon - Return to main dashboard
- Projects - View all projects
- Tests - Access test profiles
- Reports - View generated reports
- Settings - Account preferences

**Statistics Cards** (Top row)
- Projects: Number of active projects
- Total Tests: All tests run across projects
- Open Issues: Unresolved findings
- Coverage: Percentage of tests implemented

**Quick Actions** (Middle section)
- Website Scanning
- Test Profiles
- Recent Test Runs

---

## 2. Creating Projects

### 2.1 Create New Project
1. Click the "New Project" button in the dashboard
2. Fill in the project details:
   - **Project Name**: Unique identifier for your project
   - **Description**: Brief description (optional)
   - **Environment**: development, staging, or production
   - **Retention Days**: How long to keep test data (default: 90)

### 2.2 Add Websites to Project
1. Go to your project
2. Click "Add Website"
3. Enter:
   - Website Name
   - Base URL (e.g., https://example.com)
   - Allowed Domains (optional)
   - Authentication Configuration (if needed)

### 2.3 Configure Authentication (Optional)
For testing authenticated areas:
1. Go to Website Settings
2. Enable "Authentication Required"
3. Provide:
   - Login URL
   - Test account credentials
   - User journey steps

---

## 3. Running Tests

### 3.1 Quick Website Scan
From Dashboard:
1. Click "New Scan"
2. Enter website URL
3. Select "Quick Public Audit"
4. Click "Scan"

### 3.2 Custom Test Profile
From Projects:
1. Go to desired project
2. Click "Run Test"
3. Select profile:
   - Quick Public Audit (25 tests)
   - Full Website Audit (73 tests)
   - Security Audit (45 tests)
   - Performance Audit (35 tests)
   - Accessibility Audit (25 tests)
   - SEO Audit (30 tests)

### 3.3 Individual Tests
1. Go to Tests → Test Catalogue
2. Browse or search tests
3. Select individual tests or categories
4. Create custom test run

### 3.4 Scheduled Tests
1. Go to Project Settings
2. Enable "Scheduled Testing"
3. Set cron expression:
   - Daily: `0 2 * * *` (2 AM daily)
   - Weekly: `0 2 * * 1` (Monday 2 AM)
   - Custom: Use crontab generator

---

## 4. Viewing Results

### 4.1 Test Run Dashboard
View test status:
- **Queued**: Waiting for execution
- **Running**: Currently executing
- **Completed**: Finished with results
- **Cancelled**: User stopped execution

### 4.2 Test Details Page
Contains:
- **Execution Information**
  - Started/Completed times
  - Duration
  - Worker used
  
- **Test Results**
  - Passed/Failed/Skipped counts
  - Progress indicator
  - Category breakdown

- **Findings List**
  - Title and severity
  - Affected URL
  - Status (Open, Resolved, False Positive)

### 4.3 Individual Finding Details
- **Impact Assessment**: Severity, confidence level
- **Evidence**: Screenshots, traces, logs
- **Reproduction Steps**: How to reproduce
- **Recommended Fix**: Remediation guidance

---

## 5. Generating Reports

### 5.1 Export Options
From any test run:
1. Click "Export Report"
2. Select format:
   - **HTML**: Interactive report with dashboards
   - **PDF**: Printable, shareable version
   - **Markdown**: Editable for documentation
   - **CSV**: Raw findings for analysis
   - **JSON**: API integration format

### 5.2 Report Contents
- Executive Summary
- Test Coverage Overview
- Findings by Severity
- Performance Metrics
- Recommendations
- Evidence Attachments

### 5.3 Sharing Reports
Reports include:
- Shareable links
- Export restrictions
- Evidence expiration dates

---

## 6. Advanced Features

### 6.1 Compare Test Runs
1. Select two test runs
2. Click "Compare"
3. View:
   - Regression analysis
   - Performance changes
   - New issues introduced

### 6.2 Custom Test Profiles
1. Go to Tests → My Profiles
2. Click "Create Profile"
3. Name and describe
4. Add custom test combinations
5. Save for reuse

### 6.3 Notifications
Configure alerts:
- Test completion
- New security issues
- Performance degradation
- Weekly summaries

### 6.4 Keyboard Shortcuts
- `⌘K` or `Ctrl+K`: Command palette
- `n`: New test run
- `r`: Refresh dashboard
- `s`: Skip current test

---

## Getting Help

- **Documentation**: Read this guide for detailed instructions
- **Community**: Join our Discord server
- **Support**: Email support@uwtp.dev
- **Feedback**: Use the feedback button in the app

## Content from ADMIN-GUIDE.md
---
# Universal Website Testing Platform - Admin Guide

## Table of Contents
1. User Management
2. System Configuration
3. Worker Management
4. Security Management
5. Monitoring & Alerts
6. Maintenance

---

## 1. User Management

### 1.1 User Roles

| Role | Permissions | Description |
|------|-------------|-------------|
| Administrator | Full access | System-wide configuration |
| Owner | Project admin | Create/edit projects, manage users |
| QA Engineer | Test execution | Create runs, manage findings |
| Developer | Evidence review | View findings, add comments |
| Viewer | Read-only | View dashboards and reports |

### 1.2 Managing Users

#### Create User
1. Navigate to Admin → Users
2. Click "Add User"
3. Enter:
   - Email
   - Full Name
   - Role
   - Password (or send invite)

#### Edit User
1. Click user in list
2. Modify:
   - Role
   - Status (Active/Inactive)
   - Notification preferences
3. Save changes

#### Bulk Operations
- Import users via CSV
- Export user list
- Deactivate multiple users

### 1.3 Permission System

#### Project-Level Permissions
- Configure in Project Settings
- Set who can:
  - Create tests
  - View results
  - Manage settings

#### Test-Level Restrictions
- Mark tests as "approval required"
- Configure risk levels
- Set execution limits

---

## 2. System Configuration

### 2.1 Global Settings

#### Test Configuration
- **Default timeout**: 300 seconds (adjust for slow sites)
- **Max concurrent tests**: Per project limit
- **Respect robots.txt**: Automatically enabled

#### Storage Settings
- **Evidence retention**: Default 90 days
- **Storage location**: Local or S3-compatible
- **Auto-cleanup**: Removes old evidence

### 2.2 API Keys (Service Accounts)

#### Generate API Key
1. Admin → API Keys
2. Click "Generate New"
3. Set:
   - Name (for identification)
   - Permissions (scopes)
   - Expiration date
4. Copy and securely store

#### Rotate API Keys
1. View current key
2. Click "Rotate"
3. New key generated (old key invalidated after grace period)

### 2.3 Webhook Configuration

#### Setup Webhook
1. Admin → Webhooks
2. Add new webhook:
   - URL endpoint
   - Events to subscribe
   - Secret for signature verification

#### Available Events
- test.run.started
- test.run.completed
- finding.created
- finding.resolved

---

## 3. Worker Management

### 3.1 Worker Types

| Worker | Purpose | Default Count |
|--------|---------|---------------|
| Browser | Playwright execution | 4 |
| Lighthouse | Performance audits | 2 |
| Security | OWASP ZAP scans | 1 |
| Performance | Load testing (k6) | 1 |
| SEO | Crawling, link checks | 1 |

### 3.2 Resource Allocation

#### Container Limits (Per Worker)
- **CPU**: 2 cores
- **Memory**: 4GB
- **Disk**: 10GB
- **Network**: Target domain only

#### Modifying Limits
1. Admin → Workers → Configuration
2. Adjust:
   - Resource limits
   - Worker image
   - Timeout settings

### 3.3 Worker Status

Monitor in Admin → Workers:
- **Running**: Active workers
- **Idle**: Available capacity
- **Error**: Failed health check
- **Maintenance**: Offline for updates

### 3.4 Scaling Workers

#### Horizontal Scaling
Increase worker count in configuration:
```
workers.browser.instances: 8
workers.lighthouse.instances: 4
```

#### Vertical Scaling
Update container resources:
```
workers.browser.resources.cpu: 4
workers.browser.resources.memory: 8GB
```

---

## 4. Security Management

### 4.1 TLS Configuration

#### Let's Encrypt
Automatic certificate management:
- Certs renewed every 60 days
- Auto-issued on domain verification
- HTTP to HTTPS redirect

#### Custom Certificates
Upload your own:
- Private key
- Certificate chain
- CA bundle

### 4.2 Rate Limiting

#### Default Limits
- 100 requests/minute per IP
- 10 requests/minute per URL
- 5 scans/hour per project

#### Custom Rate Limits
Configure in Admin → Security:
- Per-endpoint limits
- Burst allowances
- Whitelist trusted IPs

### 4.3 Secret Management

#### Store Credentials
1. Admin → Secrets
2. Add new:
   - Name (reference key)
   - Value (encrypted)
   - Scope (global/project)

#### Access Controls
- Workers use reference keys, not actual values
- Secrets never appear in logs
- Audit trail of access

### 4.4 Vulnerability Management

#### Scan Dependencies
Weekly automated scans:
- Check for known CVEs
- Alert on high-severity issues
- Auto-generate update PRs

#### Security Headers
Enforced on all responses:
- Content-Security-Policy
- X-Frame-Options
- X-Content-Type-Options
- Strict-Transport-Security

---

## 5. Monitoring & Alerts

### 5.1 Dashboard Metrics

Admin → Monitoring shows:
- **Worker Utilization**: CPU, memory usage
- **Queue Depth**: Pending test runs
- **Success Rate**: Percentage of completed tests
- **Average Runtime**: Median test duration

### 5.2 Alert Channels

#### Configured Channels
- **Slack**: Webhook integration
- **Email**: SMTP configuration
- **PagerDuty**: On-call rotations
- **Webhook**: Custom endpoints

### 5.3 Alert Rules

#### Default Alerts
- Worker offline
- Queue > 100 items
- Success rate < 95%
- Database unreachable
- Disk space < 10%

#### Custom Alerts
Create in Admin → Alerts:
- Metric threshold
- Notification channel
- Schedule (always/scheduled)

### 5.4 Log Management

#### Log Levels
- **DEBUG**: Detailed debugging info
- **INFO**: Normal operations
- **WARNING**: Unexpected conditions
- **ERROR**: Failed operations
- **CRITICAL**: System issues

#### Log Retention
- Logs kept for 30 days
- Export available for compliance
- Search by correlation ID

---

## 6. Maintenance

### 6.1 Regular Maintenance Tasks

#### Daily
- Check worker health
- Review error logs
- Clean temporary files

#### Weekly
- Update tool adapters
- Review security alerts
- Check database backups

#### Monthly
- Rotate logs
- Update dependencies
- Review user permissions

### 6.2 Backup & Restore

#### Database Backup
Automated daily backups:
- Stored in secure object storage
- 30-day retention
- Point-in-time recovery

#### Manual Backup
Trigger backup in Admin → Backup:
- Creates immediate snapshot
- Returns backup ID for restore

#### Restore Process
1. Stop platform services
2. Admin → Backup → Restore
3. Select backup ID
4. Confirm restoration
5. Restart services

### 6.3 System Updates

#### Rolling Updates
1. Admin → Updates
2. View available updates
3. Apply:
   - Minor updates: Safe during operation
   - Major updates: Scheduled maintenance window

#### Update Process
- Workers updated individually
- Zero-downtime deployment
- Health checks before traffic shift

### 6.4 Troubleshooting Checklist

| Symptom | Likely Cause | Resolution |
|---------|--------------|------------|
| Slow tests | Low worker resources | Increase CPU/memory |
| Queue backing up | Worker crashes | Check worker logs |
| Test failures | Tool version issues | Update adapter |
| Login issues | Auth service down | Check auth logs |
| Reports empty | Database issues | Run connection test |

---

## Appendix A: CLI Commands

### Platform CLI (uwtp-cli)
```bash
# View status
uwtp status

# List projects
uwtp projects list

# Run test
uwtp test run https://example.com --profile quick

# View worker logs
uwtp workers logs --worker browser-1

# Backup database
uwtp backup create --name manual-backup

# Restore backup
uwtp backup restore <backup-id>
```

## Appendix B: Environment Variables Reference

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| DATABASE_URL | Yes | - | Neon PostgreSQL connection |
| SECRET_KEY | Yes | - | JWT signing key |
| REDIS_URL | No | localhost:6379 | Redis for queues |
| MAX_WORKERS | No | 4 | Concurrent worker limit |
| LOG_LEVEL | No | INFO | Logging verbosity |
| ALLOWED_ORIGINS | No | * | CORS origins |

---

## Support

- Email: admin-support@uwtp.dev
- Phone: +1 (555) 123-4567
- Hours: 24/7 for critical issues

## Content from TECHNICAL-DOCS.md
---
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

## Content from TESTING-GUIDE.md
---
# Universal Website Testing Platform - Testing Guide

## Table of Contents
1. Overview of Testing Process
2. Test Categories Explained
3. How to Run Tests
4. Interpreting Results
5. Best Practices
6. Common Issues and Solutions
7. Retesting

---

## 1. Overview of Testing Process

### 1.1 Test Execution Flow

When you submit a test run, the platform follows this process:

1. **Validation**: URL is validated and scope is determined
2. **Queueing**: Test is added to the execution queue
3. **Discovery**: Website is crawled to find pages/forms
4. **Execution**: Tests run in isolated containers
5. **Collection**: Evidence (screenshots, traces) is gathered
6. **Normalization**: Results are converted to standard format
7. **Storage**: Data is saved to database
8. **Reporting**: User-facing report is generated

### 1.2 Execution Modes

| Mode | Description | When to Use |
|------|-------------|-------------|
| Automated | Runs without intervention | Quick scans, scheduled tests |
| Browser Automated | Playwright-driven | UI, navigation, form tests |
| Tool-assisted | Requires external tools | Security, performance, SEO |
| Authenticated | Requires login | Member areas, checkout flows |
| Manual-assisted | Human verification needed | Complex user journeys |

### 1.3 Safety Controls

The platform includes these safety features:
- **Target Scope**: Only tests allowed domains
- **Rate Limits**: Prevents overwhelming servers
- **Timeout**: Auto-cancels long-running tests
- **SSL Required**: HTTPS-only testing
- **robots.txt Respect**: Honors crawl directives

---

## 2. Test Categories Explained

### 2.1 Functional Testing (Tests 1-14)
**Purpose**: Verify that website features work correctly

**Key Tests**:
- **Functional Testing**: End-to-end feature verification
- **UI Testing**: Button clicks, menu navigation, form submissions
- **E2E Testing**: Complete user journeys from start to finish

**What to Expect**:
- Screenshots of each step
- Console logs for errors
- Network request/response data

### 2.2 UI & Responsive Testing (Tests 15-24)
**Purpose**: Ensure consistent experience across devices

**Key Tests**:
- **Responsive Testing**: Layout on mobile, tablet, desktop
- **Cross-browser**: Chrome, Firefox, Safari, Edge
- **Visual Regression**: Unintended UI changes
- **Browser Console**: JavaScript errors

**Viewport Matrix**:
| Device | Width | Height |
|--------|-------|--------|
| Mobile Portrait | 375px | 667px |
| Tablet Portrait | 768px | 1024px |
| Desktop | 1366px | 768px |

### 2.3 Performance Testing (Tests 25-34)
**Purpose**: Measure speed and resource efficiency

**Key Tests**:
- **Page Load**: Time to fully load page
- **Core Web Vitals**: 
  - LCP (Largest Contentful Paint) < 2.5s
  - INP (Interaction to Next Paint) < 200ms
  - CLS (Cumulative Layout Shift) < 0.1

**Performance Score**:
- **90-100**: Fast and reliable
- **50-89**: Needs improvement
- **0-49**: Significant issues

### 2.4 Security Testing (Tests 35-46)
**Purpose**: Identify security vulnerabilities

**⚠️ IMPORTANT**: These tests require explicit authorization!

| Test | Severity | Description |
|------|----------|-------------|
| XSS | Critical | Cross-site scripting injection |
| SQL Injection | Critical | Database query manipulation |
| Authentication | High | Login, session handling |
| CSRF | High | Cross-site request forgery |
| Security Headers | Medium | CSP, HSTS, X-Frame-Options |

**Scan Types**:
- **Passive**: Safe to run on any site
- **Active**: Requires permission, can affect availability

### 2.5 SEO Testing (Tests 47-56)
**Purpose**: Improve search engine visibility

**Key Areas**:
- **Technical SEO**: Robots.txt, sitemap, canonical tags
- **Content SEO**: Meta titles, descriptions, headings
- **Link SEO**: Broken internal/external links
- **Structured Data**: Schema.org markup

### 2.6 Accessibility Testing (Tests 57-63)
**Purpose**: Ensure site is usable by everyone

**WCAG 2.2 Compliance**:
- **Level A**: Minimum requirements
- **Level AA**: Standard (recommended)
- **Level AAA**: Enhanced (not always practical)

**Testing Checklist**:
- [ ] Color contrast ≥ 4.5:1
- [ ] Keyboard navigable
- [ ] Screen reader compatible
- [ ] Alternative text for images
- [ ] Form labels associated

### 2.7 Reliability Testing (Tests 64-73)
**Purpose**: Ensure consistent availability and functionality

**Key Metrics**:
- **Uptime**: Percentage of time site is available
- **Error Rate**: Frequency of 4xx/5xx responses
- **Load Time**: Response time under normal conditions

---

## 3. How to Run Tests

### 3.1 Quick Start: One Website Scan

1. From Dashboard, click **"New Scan"**
2. Enter website URL (e.g., https://example.com)
3. Select **"Quick Public Audit"** profile
4. Click **"Scan"**
5. Wait 2-5 minutes for results

### 3.2 Custom Test Selection

1. Go to **Tests** → **Test Catalogue**
2. Filter by category:
   - Functional
   - UI
   - Performance
   - Security
   - SEO
   - Accessibility
   - Reliability
3. Checkboxes to select specific tests
4. Click **"Run Selected Tests"**

### 3.3 Create Test Profile

1. Go to **Tests** → **Profiles**
2. Click **"Create Profile"**
3. Name your profile (e.g., "E-commerce Audit")
4. Add tests:
   - Functional: All functional tests
   - Security: All security tests
   - Performance: Key performance tests
5. Save for reuse

### 3.4 Scheduled Testing

1. Go to Project Settings
2. Enable **"Scheduled Testing"**
3. Set cron expression:
   - Daily: `0 2 * * *` (2 AM daily)
   - Weekly: `0 2 * * 1` (Monday 2 AM)
   - Monthly: `0 2 1 * *` (1st of month)

---

## 4. Interpreting Results

### 4.1 Test Status Icons

| Icon | Meaning | Action |
|------|---------|--------|
| ✅ | Passed | No action needed |
| ❌ | Failed | Fix or mark as false positive |
| ⏸️ | Blocked | Missing credentials/prerequisites |
| ⏭️ | Skipped | Not applicable to this website |
| ❓ | Inconclusive | Re-run or check manually |

### 4.2 Severity Levels

| Severity | Color | Priority | Response Time |
|----------|-------|----------|---------------|
| Critical | 🔴 Red | Immediate | Fix before production |
| High | 🟠 Orange | Today | Fix within 24h |
| Medium | 🟡 Yellow | This week | Fix soon |
| Low | 🟢 Green | When possible | Fix in future |
| Info | 🔵 Blue | N/A | Informational |

### 4.3 Finding Details

Each finding includes:

1. **Title**: Brief description
2. **Description**: Detailed explanation
3. **Severity**: Impact level
4. **Affected URL**: Where issue occurs
5. **Evidence**: Screenshots, traces
6. **Steps to Reproduce**: How to see the issue
7. **Expected**: What should happen
8. **Actual**: What actually happened
9. **Recommended Fix**: How to resolve

### 4.4 Coverage Metrics

**Total Coverage**: Percentage of tests executed
**Passed Coverage**: Percentage of tests that passed
**Issue Density**: Average findings per 100 tests

---

## 5. Best Practices

### 5.1 Before Running Tests

1. **Define Scope**: Know which pages to include/exclude
2. **Provide Credentials**: If testing authenticated areas
3. **Schedule Wisely**: Avoid peak business hours
4. **Review Profile**: Select appropriate test profile

### 5.2 During Testing

1. **Monitor Progress**: Check dashboard for status
2. **Don't Interrupt**: Let tests complete
3. **Review Findings**: Mark false positives early

### 5.3 After Testing

1. **Prioritize Findings**: Critical first
2. **Create Tickets**: Link findings to bug tracker
3. **Retest Fixes**: Verify remediation
4. **Update Reports**: Show improvement

### 5.4 Security Testing Guidelines

⚠️ **Only perform security tests on:**
- Your own website
- Sites with explicit written permission
- Test environments

**Never test:**
- Production sites without approval
- High-traffic sites during peak hours
- Sites you don't own or have permission for

---

## 6. Common Issues and Solutions

### 6.1 Tests Queued for Too Long

**Possible Causes**:
- Worker pool is full
- Other tests are running
- Queue has backlog

**Solutions**:
- Wait for worker availability
- Contact admin about capacity
- Reduce concurrent test count

### 6.2 Tests Blocked: Authentication Required

**Symptoms**: "Blocked" or "Skipped" status

**Solutions**:
- Configure test account credentials
- Update login flow steps
- Whitelist login URL in scope

### 6.3 Browser Tests Failing

**Possible Causes**:
- Element selectors outdated
- JavaScript errors on page
- Timing issues

**Solutions**:
- Update test selectors
- Add wait conditions
- Check console for errors

### 6.4 Performance Test Errors

**Possible Causes**:
- Target site down
- Network timeout
- Resource limits

**Solutions**:
- Check site availability
- Increase timeout
- Reduce test load

### 6.5 False Positive Findings

**Security findings often have false positives**:
- XSS test detecting search parameter (may be handled)
- Security headers flagged by simple check (may be secure)

**Solutions**:
- Mark as "False Positive"
- Add comment with reasoning
- Document in project notes

---

## 7. Retesting

### 7.1 When to Retest

1. **After Fixes**: Verify remediation
2. **Schedule Review**: Periodic quality checks
3. **New Features**: Test new functionality
4. **Performance Issues**: Check after optimizations

### 7.2 Compare Test Runs

1. Go to Reports
2. Select two test runs
3. Click "Compare"
4. View:
   - New issues introduced
   - Fixed issues
   - Performance changes
   - Coverage differences

### 7.3 Regression Testing

**Best Practice**: Add to daily/weekly schedule
**Coverage**: Run full profile on staging
**Automation**: Schedule tests via cron

---

## Quick Reference Card

### Test Profiles
| Profile | Tests | Best For |
|---------|-------|----------|
| Quick | 25 | Initial checkup |
| Full | 73 | Comprehensive audit |
| Security | 45 | Security review |
| Performance | 35 | Speed audit |
| SEO | 30 | Search optimization |
| Accessibility | 25 | Compliance check |

### Run Command (CLI)
```bash
# Quick scan
uwtp scan https://example.com

# Full profile
uwtp scan https://example.com --profile full

# Specific tests
uwtp scan https://example.com --tests 1,2,3,4

# Scheduled
uwtp schedule "0 2 * * *" https://example.com
```

---

## Need Help?

- **Documentation**: Read this guide for detailed instructions
- **Community**: Join our Discord server
- **Support**: Email support@uwtp.dev
- **Feedback**: Use the feedback button in the app

## Content from SELECTED-TOOLS-REFERENCE.md
---
# Selected Tools Reference

This document serves as a reference for the UI/UX tools selected for the Universal Website Testing Platform.

## Landing Pages Tools

| Tool | License | Primary Use | Implementation Notes |
|------|---------|-------------|---------------------|
| **Penpot** | MPL-2.0 | UI Design & Prototypes | Open-source Figma alternative for creating landing page designs and wireframes. Use for high-fidelity mockups. |
| **Excalidraw** | MIT | Wireframing & Diagrams | Fast low-fidelity wireframes and user-flow diagrams. Great for initial concept sketches. |
| **Tailwind CSS** | MIT | CSS Framework | Utility CSS framework for responsive dark/light themes. Core styling foundation. |
| **Magic UI** | MIT | Hero sections, animations | Animated bento grids, spotlight cards, marquees. Use for eye-catching landing page sections. |
| **Flowbite** | MIT | UI Blocks | Open-source Tailwind components including navbars, modals, pricing tables. |
| **Meraki UI** | MIT | Landing sections | Responsive Tailwind landing-page sections and components. |
| **Motion (Framer Motion)** | MIT | Animations | Scroll animations, drawer springs, layout transitions. Use for smooth interactions. |

## Dashboard Tools

| Tool | License | Primary Use | Implementation Notes |
|------|---------|-------------|---------------------|
| **shadcn/ui** | MIT | React Components | Copy-pasteable, customizable React/Next.js SaaS UI components. |
| **Radix UI** | MIT | Headless Primitives | Accessible dialogs, drawers, tabs, menus, dropdowns. |
| **Tremor** | Apache-2.0 | Analytics Charts | React/Tailwind KPI cards, trackers, and analytics charts. |
| **TailAdmin** | MIT | Dashboard Template | Complete open-source Next.js + Tailwind dashboard template. |
| **CoreUI Free** | MIT | Admin Layout | Open-source admin dashboard layout and UI components. |
| **Recharts** | MIT | Data Visualization | Composable React charts for analytics views. |
| **Apache ECharts** | Apache-2.0 | Charts & Gauges | High-performance interactive charts, gauges, heatmaps. |
| **TanStack Table** | MIT | Data Tables | Headless sorting, filtering, pagination for large datasets. |
| **cmdk** | MIT | Command Palette | Fast ⌘K keyboard navigation and search overlays. |
| **Lucide** | ISC | Icons | Crisp open-source SVG icons across all UI components. |

## Implementation Strategy

### Landing Page
1. Use **Penpot** for initial design mockups
2. Implement with **Tailwind CSS** + **Flowbite** components
3. Add animations with **Framer Motion** + **Magic UI**
4. Create wireframes in **Excalidraw** for user flows

### Dashboard
1. Use **shadcn/ui** as the base component library
2. Implement complex components with **Radix UI** primitives
3. Display analytics with **Tremor** and **Recharts**
4. Handle data tables with **TanStack Table**
5. Add keyboard shortcuts with **cmdk**
6. Use **Lucide** icons throughout

## Project Structure for Components

```
apps/web/components/
├── landing/
│   ├── hero-section.tsx      # Magic UI animations
│   ├── features-section.tsx  # Framer Motion
│   ├── test-results.tsx      # Recharts/Tremor
│   └── pricing-section.tsx   # Flowbite blocks
├── ui/
│   ├── button.tsx            # shadcn/ui pattern
│   ├── card.tsx              # Radix UI styled
│   ├── dialog.tsx            # Radix primitives
│   ├── table.tsx             # TanStack Table
│   └── chart.tsx             # Recharts wrapper
└── dashboard/
    ├── sidebar.tsx           # Radix Navigation Menu
    ├── metrics-cards.tsx     # Tremor KPI cards
    ├── activity-timeline.tsx # Recharts line chart
    └── recent-runs.tsx       # TanStack Table
```

## Installation Commands

```bash
# Install all dependencies
npm install \
  @radix-ui/react-dialog \
  @radix-ui/react-dropdown-menu \
  @radix-ui/react-tabs \
  @radix-ui/react-alert-dialog \
  @radix-ui/react-progress \
  @radix-ui/react-scroll-area \
  @radix-ui/react-slider \
  @radix-ui/react-switch \
  @radix-ui/react-toast \
  @radix-ui/react-tooltip \
  @radix-ui/react-popover \
  @radix-ui/react-hover-card \
  @radix-ui/react-radio-group \
  @radix-ui/react-checkbox \
  @radix-ui/react-menubar \
  @radix-ui/react-navigation-menu \
  @radix-ui/react-slot \
  lucide-react \
  tailwindcss-animate \
  recharts \
  echarts \
  react-hook-form \
  zod \
  @hookform/resolvers \
  framer-motion \
  lottie-react \
  @tanstack/react-table \
  react-cmdk \
  sonner
```

## Notes
- All selected tools are open-source with permissive licenses
- Consistent design system using Tailwind CSS tokens
- Accessible components following WCAG standards
- Optimized for Vercel deployment
