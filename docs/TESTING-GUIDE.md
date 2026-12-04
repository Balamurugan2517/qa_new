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