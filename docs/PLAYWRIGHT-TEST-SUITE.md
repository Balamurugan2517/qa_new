# Playwright End-to-End Test Suite

## Table of Contents
1. [Setup](#setup)
2. [Project Structure](#project-structure)
3. [Test Configuration](#test-configuration)
4. [End-to-End Tests](#end-to-end-tests)
5. [UI Tests](#ui-tests)
6. [Functional Tests](#functional-tests)
7. [Security Tests](#security-tests)
8. [Accessibility Tests](#accessibility-tests)
9. [Performance Tests](#performance-tests)
10. [Running Tests](#running-tests)

---

## 1. Setup

### 1.1 Install Dependencies
```bash
# Install Playwright
npm install -D @playwright/test

# Install browsers
npx playwright install

# For Chromium-only (faster)
npx playwright install chromium
```

### 1.2 Initialize Test Project
```bash
npx playwright codegen https://localhost:3000
```

---

## 2. Project Structure

```
tests/
├── playwright.config.ts
├── e2e/
│   ├── auth.spec.ts
│   ├── dashboard.spec.ts
│   ├── projects.spec.ts
│   ├── tests-run.spec.ts
│   └── reports.spec.ts
├── ui/
│   ├── components.spec.ts
│   ├── navigation.spec.ts
│   └── responsiveness.spec.ts
├── functional/
│   ├── navigation.spec.ts
│   ├── forms.spec.ts
│   └── workflows.spec.ts
├── security/
│   ├── auth.spec.ts
│   ├── headers.spec.ts
│   └── xss.spec.ts
├── accessibility/
│   ├── landmarks.spec.ts
│   └── navigation.spec.ts
└── performance/
    ├── metrics.spec.ts
    └── responsiveness.spec.ts
```

---

## 3. Test Configuration

### playwright.config.ts
```typescript
import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
  testDir: './tests',
  testMatch: '**/*.spec.ts',
  
  /* Run tests in parallel */
  fullyParallel: true,
  
  /* Fail build on CI if test failures exist */
  forbidOnly: !!process.env.CI,
  
  /* Retry on CI only */
  retries: process.env.CI ? 2 : 0,
  
  /* Use 1 worker for local, auto for CI */
  workers: process.env.CI ? 1 : undefined,
  
  /* Reporter configurations */
  reporter: [
    ['list'],
    ['html', { open: 'never' }],
    ['json', { outputFile: 'test-results.json' }],
  ],
  
  /* Global setup */
  use: {
    baseURL: process.env.NEXT_PUBLIC_APP_URL || 'http://localhost:3000',
    trace: 'on-first-retry',
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
    headless: true,
  },

  /* Configure projects for different browsers */
  projects: [
    {
      name: 'Chromium',
      use: { ...devices['Desktop Chrome'] },
    },
    {
      name: 'Firefox',
      use: { ...devices['Desktop Firefox'] },
    },
    {
      name: 'WebKit',
      use: { ...devices['Desktop Safari'] },
    },
    /* Test against mobile devices */
    {
      name: 'Mobile Chrome',
      use: { ...devices['Pixel 5'] },
    },
    {
      name: 'Mobile Safari',
      use: { ...devices['iPhone 12'] },
    },
  ],
});
```

---

## 4. End-to-End Tests

### e2e/dashboard.spec.ts
```typescript
import { test, expect } from '@playwright/test';

test.describe('Dashboard Page', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/dashboard');
    await page.evaluate(() => localStorage.clear());
  });

  test('should display dashboard header', async ({ page }) => {
    await expect(page.locator('text=Dashboard')).toBeVisible();
    await expect(page.locator('text=UWTP')).toBeVisible();
  });

  test('should display stats cards', async ({ page }) => {
    const statsCards = page.locator('[data-testid="stats-card"]');
    await expect(statsCards).toHaveCount(4);
    
    await expect(page.locator('text=Projects')).toBeVisible();
    await expect(page.locator('text=Total Tests')).toBeVisible();
    await expect(page.locator('text=Open Issues')).toBeVisible();
    await expect(page.locator('text=Coverage')).toBeVisible();
  });

  test('should navigate to new scan', async ({ page }) => {
    await page.click('button:has-text("New Scan")');
    await expect(page.locator('input[type="url"]')).toBeVisible();
  });

  test('should handle responsive layout', async ({ page }) => {
    await page.setViewportSize({ width: 375, height: 667 });
    await expect(page.locator('nav')).toBeVisible();
    await page.setViewportSize({ width: 1920, height: 1080 });
  });
});
```

### e2e/projects.spec.ts
```typescript
import { test, expect } from '@playwright/test';

test.describe('Projects Management', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/projects');
  });

  test('should display projects page', async ({ page }) => {
    await expect(page.locator('text=Projects')).toBeVisible();
    await expect(page.locator('button:has-text("New Project")')).toBeVisible();
  });

  test('should create new project', async ({ page }) => {
    await page.click('button:has-text("New Project")');
    
    await page.fill('[name="name"]', 'Test Project');
    await page.fill('[name="description"]', 'A test project for UWTP');
    
    await page.click('button:has-text("Create")');
    
    await expect(page.locator('text=Project created successfully')).toBeVisible();
  });

  test('should edit existing project', async ({ page }) => {
    await page.click('button[aria-label="Edit project"]');
    
    await page.fill('[name="name"]', 'Updated Project Name');
    await page.click('button:has-text("Save")');
    
    await expect(page.locator('text=Project updated successfully')).toBeVisible();
  });
});
```

---

## 5. UI Tests (Radix UI Components)

### ui/components.spec.ts
```typescript
import { test, expect } from '@playwright/test';

test.describe('UI Components', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/dashboard');
  });

  test('button component states', async ({ page }) => {
    // Default button
    const defaultBtn = page.locator('button').first();
    await expect(defaultBtn).toBeVisible();
    
    // Hover state
    await defaultBtn.hover();
    await expect(defaultBtn).toHaveCSS('background-color');
    
    // Click state
    await defaultBtn.click();
  });

  test('card component', async ({ page }) => {
    const cards = page.locator('[data-testid="card"]');
    await expect(cards).toHaveCountGreaterThan(0);
    
    // Check card structure
    const firstCard = cards.first();
    await expect(firstCard.locator('h3')).toBeVisible();
    await expect(firstCard.locator('p')).toBeVisible();
  });

  test('modal/dialog component', async ({ page }) => {
    await page.click('button:has-text("Open Modal")');
    
    const modal = page.locator('[role="dialog"]');
    await expect(modal).toBeVisible();
    
    await page.click('button[aria-label="Close"]');
    await expect(modal).toBeHidden();
  });

  test('tabs component', async ({ page }) => {
    const tabs = page.locator('[role="tab"]');
    await expect(tabs).toHaveCount(3);
    
    await tabs.nth(1).click();
    await expect(tabs.nth(1)).toHaveAttribute('aria-selected', 'true');
  });

  test('dropdown menu component', async ({ page }) => {
    await page.click('[data-testid="dropdown-trigger"]');
    
    const menu = page.locator('[role="menu"]');
    await expect(menu).toBeVisible();
    
    await page.click('text=Settings');
    await expect(menu).toBeHidden();
  });
});
```

---

## 6. Functional Tests

### functional/navigation.spec.ts
```typescript
import { test, expect } from '@playwright/test';

test.describe('Navigation', () => {
  test('should show navigation menu on desktop', async ({ page }) => {
    await page.setViewportSize({ width: 1200, height: 800 });
    await page.goto('/dashboard');
    
    const navItems = page.locator('nav a');
    await expect(navItems).toHaveCount(5);
  });

  test('should navigate between pages', async ({ page }) => {
    await page.setViewportSize({ width: 1200, height: 800 });
    
    // Navigate to Projects
    await page.click('text=Projects');
    await expect(page.locator('h1')).toHaveText('Projects');
    
    // Navigate to Tests
    await page.click('text=Tests');
    await expect(page.locator('h1')).toHaveText('Test Profiles');
  });

  test('should handle 404 page', async ({ page }) => {
    await page.goto('/non-existent-page');
    await expect(page.locator('text=Page Not Found')).toBeVisible();
  });
});
```

### functional/forms.spec.ts
```typescript
import { test, expect } from '@playwright/test';

test.describe('Form Validation', () => {
  test('project creation form validation', async ({ page }) => {
    await page.goto('/projects');
    await page.click('button:has-text("New Project")');
    
    // Submit empty form
    await page.click('button[type="submit"]');
    
    // Check validation errors
    await expect(page.locator('.text-destructive')).toContainText('required');
  });

  test('email validation', async ({ page }) => {
    await page.goto('/auth/register');
    
    await page.fill('[name="email"]', 'invalid-email');
    await page.fill('[name="password"]', 'password123');
    
    await page.click('button[type="submit"]');
    
    await expect(page.locator('.text-destructive')).toContainText('valid email');
  });
});
```

---

## 7. Security Tests

### security/auth.spec.ts
```typescript
import { test, expect } from '@playwright/test';

test.describe('Authentication Security', () => {
  test('should not expose authentication errors in production', async ({ page }) => {
    await page.goto('/api/v1/auth/login');
    
    const response = await page.request.post('/api/v1/auth/login', {
      data: { email: 'test@test.com', password: 'wrong' }
    });
    
    const text = await response.text();
    expect(text).not.toContain('User not found');
    expect(text).not.toContain('Invalid password');
  });

  test('should have secure cookie settings', async ({ page }) => {
    await page.goto('/');
    
    const cookies = await page.context().cookies();
    const sessionCookie = cookies.find(c => c.name === 'session');
    
    if (sessionCookie) {
      expect(sessionCookie.secure).toBe(true);
      expect(sessionCookie.httpOnly).toBe(true);
    }
  });
});
```

### security/headers.spec.ts
```typescript
import { test, expect } from '@playwright/test';

test.describe('Security Headers', () => {
  test('should have security headers', async ({ page }) => {
    const response = await page.goto('/');
    
    expect(response?.headers().get('x-frame-options')).not.toBeNull();
    expect(response?.headers().get('x-content-type-options')).toBe('nosniff');
    expect(response?.headers().get('strict-transport-security')).not.toBeNull();
  });
});
```

---

## 8. Accessibility Tests

### accessibility/landmarks.spec.ts
```typescript
import { test, expect } from '@playwright/test';

test.describe('Accessibility - Landmarks', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/dashboard');
  });

  test('should have main landmark', async ({ page }) => {
    const main = page.locator('main, [role="main"]');
    await expect(main).toBeVisible();
  });

  test('should have navigation landmark', async ({ page }) => {
    const nav = page.locator('nav, [role="navigation"]');
    await expect(nav).toBeVisible();
  });

  test('should have proper heading structure', async ({ page }) => {
    const h1 = page.locator('h1');
    await expect(h1).toHaveCount(1);
    
    const h2 = page.locator('h2');
    await expect(h2.count()).toBeGreaterThan(0);
  });

  test('images should have alt text', async ({ page }) => {
    const images = page.locator('img');
    const count = await images.count();
    
    for (let i = 0; i < count; i++) {
      await expect(images.nth(i)).toHaveAttribute('alt');
    }
  });
});
```

---

## 9. Performance Tests

### performance/metrics.spec.ts
```typescript
import { test, expect } from '@playwright/test';

test.describe('Performance Metrics', () => {
  test('page load time', async ({ page }) => {
    const startTime = Date.now();
    await page.goto('/');
    const loadTime = Date.now() - startTime;
    
    expect(loadTime).toBeLessThan(3000); // 3 seconds
  });

  test('first contentful paint', async ({ page }) => {
    const metrics = await page.evaluate(() => {
      return new Promise(resolve => {
        const observer = new PerformanceObserver(list => {
          const entries = list.getEntries();
          const fcp = entries[0] as PerformanceEntry;
          resolve(fcp.startTime);
        });
        observer.observe({ entryTypes: ['paint'] });
      });
    });
    
    expect(metrics).toBeLessThan(2000); // 2 seconds
  });

  test('largest contentful paint', async ({ page }) => {
    await page.goto('/');
    
    const lcp = await page.evaluate(() => {
      return new Promise(resolve => {
        const observer = new PerformanceObserver(list => {
          const entries = list.getEntries();
          const lastEntry = entries[entries.length - 1] as any;
          resolve(lastEntry.startTime);
        });
        observer.observe({ entryTypes: ['largest-contentful-paint'] });
      });
    });
    
    expect(lcp).toBeLessThan(2500); // 2.5 seconds
  });
});
```

---

## 10. Running Tests

### Local Development
```bash
# Run all tests
npm test

# Run specific test file
npx playwright test e2e/dashboard.spec.ts

# Run tests in headed mode (with browser visible)
npx playwright test --headed

# Debug mode
npx playwright test --debug

# Generate test report
npx playwright show-report
```

### CI/CD Integration
```yaml
# GitHub Actions example
name: E2E Tests
on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: '20'
      - run: npm ci
      - run: npm run build
      - run: npx playwright install
      - run: npm test
      - uses: actions/upload-artifact@v4
        if: always()
        with:
          name: test-results
          path: test-results/
```

### Test Commands Reference
```bash
# Run tests
npm test                          # All tests
npm run test:e2e                 # E2E only
npm run test:ui                  # UI components
npm run test:security            # Security tests

# Generate test coverage
npm run test:coverage            # Coverage report

# Watch mode (development)
npm run test:watch

# Debug tests
npm run test:debug
```

---

## Test Report Generator Script

Create a script to generate test reports:

```javascript
// scripts/generate-test-report.js
const fs = require('fs');
const path = require('path');

async function generateTestReport() {
  const resultsDir = './test-results';
  const reportDir = './test-reports';
  
  // Create report directory
  if (!fs.existsSync(reportDir)) {
    fs.mkdirSync(reportDir, { recursive: true });
  }
  
  // Generate HTML report
  const htmlTemplate = `
<!DOCTYPE html>
<html>
<head>
  <title>Test Results Report</title>
  <style>
    body { font-family: Arial, sans-serif; margin: 40px; }
    .test-pass { color: green; }
    .test-fail { color: red; }
  </style>
</head>
<body>
  <h1>Test Results Report</h1>
  <p>Generated: ${new Date().toISOString()}</p>
  <!-- Results will be inserted here -->
</body>
</html>`;
  
  fs.writeFileSync(path.join(reportDir, 'index.html'), htmlTemplate);
  console.log('Report generated in test-reports/');
}

generateTestReport();
```