/**
 * Test Catalogue - 73 Website Testing Categories
 * Each test has: ID, name, category, priority, execution mode
 */

export const testCatalogue = [
  // Functional Testing (1-14)
  { id: 1, checklistNo: 1, name: "Functional testing", category: "functional", priority: "high", mode: "automated" },
  { id: 2, checklistNo: 2, name: "UI testing", category: "functional", priority: "high", mode: "automated" },
  { id: 3, checklistNo: 3, name: "End-to-end (E2E) testing", category: "functional", priority: "high", mode: "automated" },
  { id: 4, checklistNo: 4, name: "Smoke testing", category: "functional", priority: "medium", mode: "automated" },
  { id: 5, checklistNo: 5, name: "Sanity testing", category: "functional", priority: "medium", mode: "automated" },
  { id: 6, checklistNo: 6, name: "Regression testing", category: "functional", priority: "high", mode: "automated" },
  { id: 7, checklistNo: 7, name: "Form validation testing", category: "functional", priority: "high", mode: "automated" },
  { id: 8, checklistNo: 8, name: "Navigation testing", category: "functional", priority: "high", mode: "automated" },
  { id: 9, checklistNo: 9, name: "Authentication testing", category: "functional", priority: "high", mode: "automated" },
  { id: 10, checklistNo: 10, name: "Authorization testing", category: "security", priority: "high", mode: "automated" },
  { id: 11, checklistNo: 11, name: "File upload testing", category: "functional", priority: "high", mode: "automated" },
  { id: 12, checklistNo: 12, name: "Search testing", category: "functional", priority: "medium", mode: "automated" },
  { id: 13, checklistNo: 13, name: "Payment testing", category: "functional", priority: "high", mode: "manual" },
  { id: 14, checklistNo: 14, name: "Error handling testing", category: "reliability", priority: "medium", mode: "automated" },

  // UI, Responsive and Compatibility Testing (15-24)
  { id: 15, checklistNo: 15, name: "Responsive testing", category: "ui", priority: "high", mode: "automated" },
  { id: 16, checklistNo: 16, name: "Cross-browser testing", category: "ui", priority: "high", mode: "automated" },
  { id: 17, checklistNo: 17, name: "Cross-device testing", category: "ui", priority: "medium", mode: "automated" },
  { id: 18, checklistNo: 18, name: "Visual regression testing", category: "ui", priority: "medium", mode: "automated" },
  { id: 19, checklistNo: 19, name: "CSS validation", category: "ui", priority: "low", mode: "automated" },
  { id: 20, checklistNo: 20, name: "HTML validation", category: "ui", priority: "medium", mode: "automated" },
  { id: 21, checklistNo: 21, name: "Font rendering testing", category: "ui", priority: "low", mode: "automated" },
  { id: 22, checklistNo: 22, name: "Image testing", category: "ui", priority: "medium", mode: "automated" },
  { id: 23, checklistNo: 23, name: "Dark-mode testing", category: "ui", priority: "low", mode: "automated" },
  { id: 24, checklistNo: 24, name: "Browser console testing", category: "ui", priority: "medium", mode: "automated" },

  // Performance Testing (25-34)
  { id: 25, checklistNo: 25, name: "Page-load testing", category: "performance", priority: "high", mode: "automated" },
  { id: 26, checklistNo: 26, name: "Core Web Vitals testing", category: "performance", priority: "high", mode: "automated" },
  { id: 27, checklistNo: 27, name: "Load testing", category: "performance", priority: "high", mode: "tool-assisted" },
  { id: 28, checklistNo: 28, name: "Stress testing", category: "performance", priority: "high", mode: "tool-assisted" },
  { id: 29, checklistNo: 29, name: "Spike testing", category: "performance", priority: "high", mode: "tool-assisted" },
  { id: 30, checklistNo: 30, name: "Endurance testing", category: "performance", priority: "high", mode: "tool-assisted" },
  { id: 31, checklistNo: 31, name: "API performance testing", category: "performance", priority: "medium", mode: "tool-assisted" },
  { id: 32, checklistNo: 32, name: "Database performance testing", category: "performance", priority: "high", mode: "tool-assisted" },
  { id: 33, checklistNo: 33, name: "Resource optimisation testing", category: "performance", priority: "medium", mode: "automated" },
  { id: 34, checklistNo: 34, name: "Network performance testing", category: "performance", priority: "medium", mode: "automated" },

  // Security Testing (35-46)
  { id: 35, checklistNo: 35, name: "Vulnerability scanning", category: "security", priority: "high", mode: "tool-assisted" },
  { id: 36, checklistNo: 36, name: "OWASP Top 10 assessment", category: "security", priority: "high", mode: "automated" },
  { id: 37, checklistNo: 37, name: "SQL injection testing", category: "security", priority: "critical", mode: "manual" },
  { id: 38, checklistNo: 38, name: "Cross-site scripting (XSS) testing", category: "security", priority: "critical", mode: "automated" },
  { id: 39, checklistNo: 39, name: "CSRF testing", category: "security", priority: "high", mode: "automated" },
  { id: 40, checklistNo: 40, name: "Authentication security testing", category: "security", priority: "high", mode: "automated" },
  { id: 41, checklistNo: 41, name: "Authorization security testing", category: "security", priority: "high", mode: "automated" },
  { id: 42, checklistNo: 42, name: "SSL/TLS testing", category: "security", priority: "high", mode: "automated" },
  { id: 43, checklistNo: 43, name: "Security header testing", category: "security", priority: "medium", mode: "automated" },
  { id: 44, checklistNo: 44, name: "Dependency security testing", category: "security", priority: "high", mode: "tool-assisted" },
  { id: 45, checklistNo: 45, name: "Secrets detection", category: "security", priority: "high", mode: "tool-assisted" },
  { id: 46, checklistNo: 46, name: "File upload security testing", category: "security", priority: "high", mode: "manual" },

  // SEO Testing (47-56)
  { id: 47, checklistNo: 47, name: "Technical SEO", category: "seo", priority: "medium", mode: "automated" },
  { id: 48, checklistNo: 48, name: "Meta tag testing", category: "seo", priority: "medium", mode: "automated" },
  { id: 49, checklistNo: 49, name: "Sitemap testing", category: "seo", priority: "medium", mode: "automated" },
  { id: 50, checklistNo: 50, name: "Robots.txt testing", category: "seo", priority: "medium", mode: "automated" },
  { id: 51, checklistNo: 51, name: "Broken link testing", category: "seo", priority: "medium", mode: "automated" },
  { id: 52, checklistNo: 52, name: "Structured data testing", category: "seo", priority: "medium", mode: "automated" },
  { id: 53, checklistNo: 53, name: "Canonical URL testing", category: "seo", priority: "medium", mode: "automated" },
  { id: 54, checklistNo: 54, name: "Mobile SEO testing", category: "seo", priority: "medium", mode: "automated" },
  { id: 55, checklistNo: 55, name: "Image SEO testing", category: "seo", priority: "low", mode: "automated" },
  { id: 56, checklistNo: 56, name: "URL and redirect testing", category: "seo", priority: "medium", mode: "automated" },

  // Accessibility Testing (57-63)
  { id: 57, checklistNo: 57, name: "WCAG accessibility testing", category: "accessibility", priority: "high", mode: "automated" },
  { id: 58, checklistNo: 58, name: "Keyboard navigation testing", category: "accessibility", priority: "high", mode: "manual" },
  { id: 59, checklistNo: 59, name: "Screen reader testing", category: "accessibility", priority: "high", mode: "manual" },
  { id: 60, checklistNo: 60, name: "Colour contrast testing", category: "accessibility", priority: "high", mode: "automated" },
  { id: 61, checklistNo: 61, name: "Image accessibility testing", category: "accessibility", priority: "medium", mode: "automated" },
  { id: 62, checklistNo: 62, name: "Form accessibility testing", category: "accessibility", priority: "high", mode: "automated" },
  { id: 63, checklistNo: 63, name: "ARIA testing", category: "accessibility", priority: "high", mode: "automated" },

  // Content and Website Reliability Testing (64-73)
  { id: 64, checklistNo: 64, name: "Content validation", category: "reliability", priority: "medium", mode: "automated" },
  { id: 65, checklistNo: 65, name: "Broken link testing", category: "reliability", priority: "medium", mode: "automated" },
  { id: 66, checklistNo: 66, name: "Image availability testing", category: "reliability", priority: "medium", mode: "automated" },
  { id: 67, checklistNo: 67, name: "HTTP status testing", category: "reliability", priority: "medium", mode: "automated" },
  { id: 68, checklistNo: 68, name: "Uptime monitoring", category: "reliability", priority: "medium", mode: "automated" },
  { id: 69, checklistNo: 69, name: "Error log testing", category: "reliability", priority: "medium", mode: "manual" },
  { id: 70, checklistNo: 70, name: "Backup and recovery testing", category: "reliability", priority: "high", mode: "manual" },
  { id: 71, checklistNo: 71, name: "Cache testing", category: "reliability", priority: "medium", mode: "automated" },
  { id: 72, checklistNo: 72, name: "DNS testing", category: "reliability", priority: "low", mode: "automated" },
  { id: 73, checklistNo: 73, name: "SSL certificate expiry testing", category: "reliability", priority: "high", mode: "automated" },
];

export type TestCategory = "functional" | "ui" | "performance" | "security" | "seo" | "accessibility" | "reliability";
export type ExecutionMode = "automated" | "tool-assisted" | "manual";

export interface TestItem {
  id: number;
  checklistNo: number;
  name: string;
  category: TestCategory;
  priority: "critical" | "high" | "medium" | "low";
  mode: ExecutionMode;
}

export const getTestsByCategory = (category: TestCategory): TestItem[] => {
  return testCatalogue.filter(test => test.category === category);
};

export const getTestsByMode = (mode: ExecutionMode): TestItem[] => {
  return testCatalogue.filter(test => test.mode === mode);
};

export const getAllTestCounts = () => {
  return {
    total: testCatalogue.length,
    automated: testCatalogue.filter(t => t.mode === "automated").length,
    tool_assisted: testCatalogue.filter(t => t.mode === "tool-assisted").length,
    manual: testCatalogue.filter(t => t.mode === "manual").length,
  };
};