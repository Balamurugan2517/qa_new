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