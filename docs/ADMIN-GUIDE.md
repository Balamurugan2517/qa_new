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