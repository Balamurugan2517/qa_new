export interface TestDefinition {
  id: number;
  checklist_number: number;
  code: string;
  name: string;
  description: string;
  category: string;
  priority: string;
  mode: string;
  access_mode: string;
  execution_class: string;
  requires_auth: boolean;
  requires_approval: boolean;
  risk_level: string;
  adapter_type: string;
  tool_name: string;
  default_timeout: number;
  prerequisites: string[];
  is_enabled: boolean;
}

export interface TestProfile {
  id: number;
  name: string;
  description: string;
  profile_type: string;
  risk_policy: string;
  require_approval: boolean;
  test_ids: number[];
  coverage: number;
}

export interface WebsiteItem {
  id: number;
  name: string;
  base_url: string;
  environment: string;
  allowed_domains: string[];
  respect_robots_txt: boolean;
}

export interface ProjectItem {
  id: number;
  name: string;
  description?: string;
  slug: string;
  default_environment: string;
  is_active: boolean;
  created_at?: string;
  websites: WebsiteItem[];
  runs_count: number;
  open_issues: number;
  last_scan_at?: string;
}

export interface TestExecutionItem {
  id: number;
  test_definition_id: number;
  checklist_number?: number;
  test_name: string;
  category: string;
  status: string;
  passed?: boolean;
  score?: number;
  tool_version?: string;
  worker_id?: string;
  duration_seconds?: number;
  output_data?: Record<string, unknown>;
  error_message?: string;
}

export interface FindingItem {
  id: number;
  run_id?: string;
  test_definition_id?: number;
  title: string;
  description: string;
  severity: string;
  status: string;
  affected_url?: string;
  recommended_fix?: string;
  notes?: string;
  first_detected_at?: string;
}

export interface TestRunItem {
  id: string;
  project_id: number;
  website_id: number;
  profile_id?: number;
  target_url: string;
  environment: string;
  status: string;
  progress_percent: number;
  tests_completed: number;
  total_tests: number;
  passed_count: number;
  failed_count: number;
  blocked_count: number;
  skipped_count: number;
  inconclusive_count: number;
  executed_count: number;
  pass_rate_percent: number;
  duration_seconds?: number;
  approval_required: boolean;
  created_at?: string;
  started_at?: string;
  completed_at?: string;
  executions?: TestExecutionItem[];
  findings?: FindingItem[];
}

export interface DashboardSummary {
  projects_count: number;
  websites_count: number;
  total_tests_catalogued: number;
  total_runs: number;
  open_issues: number;
  avg_pass_rate_percent: number;
  severity_breakdown: Record<string, number>;
  recent_runs: TestRunItem[];
}

const API_BASE = "/api/v1";

async function apiFetch<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers || {}),
    },
  });
  if (!res.ok) {
    let msg = `Request failed (${res.status})`;
    try {
      const err = await res.json();
      msg = err.message || err.detail || msg;
    } catch {
      // ignore
    }
    throw new Error(msg);
  }
  if (res.status === 204) return undefined as T;
  return res.json();
}

export const api = {
  getDashboardSummary: () => apiFetch<DashboardSummary>("/tests/dashboard/summary"),
  getProjects: () => apiFetch<ProjectItem[]>("/projects/"),
  createProject: (payload: { name: string; description?: string; default_environment?: string; base_url?: string }) =>
    apiFetch<ProjectItem>("/projects/", { method: "POST", body: JSON.stringify(payload) }),
  deleteProject: (id: number) => apiFetch<void>(`/projects/${id}`, { method: "DELETE" }),
  getDefinitions: (params?: { category?: string; access_mode?: string; search?: string }) => {
    const sp = new URLSearchParams();
    if (params?.category) sp.set("category", params.category);
    if (params?.access_mode) sp.set("access_mode", params.access_mode);
    if (params?.search) sp.set("search", params.search);
    const qs = sp.toString();
    return apiFetch<TestDefinition[]>(`/tests/definitions${qs ? `?${qs}` : ""}`);
  },
  getProfiles: () => apiFetch<TestProfile[]>("/tests/profiles"),
  createRun: (payload: {
    target_url?: string;
    website_id?: number;
    project_id?: number;
    profile_id?: number;
    test_ids?: number[];
    environment?: string;
    authorized?: boolean;
    approved?: boolean;
    allow_private_targets?: boolean;
    run_sync?: boolean;
  }) => apiFetch<TestRunItem>("/tests/runs", { method: "POST", body: JSON.stringify(payload) }),
  getRuns: () => apiFetch<TestRunItem[]>("/tests/runs"),
  getRun: (id: string) => apiFetch<TestRunItem>(`/tests/runs/${id}`),
  cancelRun: (id: string) => apiFetch<TestRunItem>(`/tests/runs/${id}/cancel`, { method: "POST" }),
  compareRuns: (id1: string, id2: string) =>
    apiFetch<{ baseline_run: TestRunItem; current_run: TestRunItem; changes: Array<{ test_definition_id: number; test_name: string; baseline_status: string; current_status: string }> }>(
      `/tests/runs/${id1}/compare/${id2}`
    ),
  getFindings: (params?: { severity?: string; status?: string; run_id?: string }) => {
    const sp = new URLSearchParams();
    if (params?.severity) sp.set("severity", params.severity);
    if (params?.status) sp.set("status", params.status);
    if (params?.run_id) sp.set("run_id", params.run_id);
    const qs = sp.toString();
    return apiFetch<FindingItem[]>(`/tests/findings${qs ? `?${qs}` : ""}`);
  },
  updateFinding: (id: number, payload: { status?: string; notes?: string }) =>
    apiFetch<{ id: number; status: string; notes?: string }>(`/tests/findings/${id}`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    }),
  getReportDownloadUrl: (runId: string, format: "pdf" | "html" | "markdown" | "csv" | "json") =>
    `${API_BASE}/tests/runs/${runId}/report?format=${format}`,
};
