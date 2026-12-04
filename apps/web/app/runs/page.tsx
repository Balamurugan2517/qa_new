"use client";

import { Suspense, useEffect, useState } from "react";
import { useSearchParams } from "next/navigation";
import { toast } from "sonner";
import {
  Activity,
  Bug,
  CheckCircle2,
  Download,
  GitCompare,
  OctagonX,
  RefreshCw,
  ShieldAlert,
  XCircle,
} from "lucide-react";

import { DashboardLayout } from "@/components/dashboard-layout";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { api, FindingItem, TestRunItem } from "@/lib/api";

const EXEC_BADGE: Record<string, string> = {
  passed: "bg-emerald-500/15 text-emerald-700 dark:text-emerald-300",
  failed: "bg-rose-500/15 text-rose-700 dark:text-rose-300",
  blocked: "bg-amber-500/15 text-amber-700 dark:text-amber-300",
  skipped: "bg-slate-500/15 text-slate-700 dark:text-slate-300",
  inconclusive: "bg-purple-500/15 text-purple-700 dark:text-purple-300",
};

const SEV_BADGE: Record<string, string> = {
  critical: "bg-rose-600 text-white",
  high: "bg-orange-500 text-white",
  medium: "bg-amber-400 text-slate-950",
  low: "bg-sky-500 text-white",
  informational: "bg-slate-500 text-white",
};

function RunsContent() {
  const searchParams = useSearchParams();
  const initialId = searchParams?.get("id") ?? null;

  const [runs, setRuns] = useState<TestRunItem[]>([]);
  const [selectedRun, setSelectedRun] = useState<TestRunItem | null>(null);
  const [tab, setTab] = useState<"executions" | "findings" | "compare">("executions");
  const [compareId, setCompareId] = useState<string>("");
  const [compareChanges, setCompareChanges] = useState<
    Array<{ test_definition_id: number; test_name: string; baseline_status: string; current_status: string }>
  >([]);

  const loadRuns = async (pickId?: string | null) => {
    try {
      const list = await api.getRuns();
      setRuns(list);
      const targetId = pickId || selectedRun?.id || list[0]?.id;
      if (targetId) {
        const detail = await api.getRun(targetId);
        setSelectedRun(detail);
      }
    } catch {
      toast.error("Failed to load test runs");
    }
  };

  useEffect(() => {
    loadRuns(initialId);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [initialId]);

  useEffect(() => {
    if (!selectedRun || !["queued", "running"].includes(selectedRun.status)) return;
    const t = setInterval(() => loadRuns(selectedRun.id), 2000);
    return () => clearInterval(t);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [selectedRun?.id, selectedRun?.status]);

  const handleCancel = async (id: string) => {
    try {
      await api.cancelRun(id);
      toast.warning("Emergency stop sent to test run");
      loadRuns(id);
    } catch {
      toast.error("Failed to cancel run");
    }
  };

  const handleFindingStatus = async (finding: FindingItem, nextStatus: string) => {
    try {
      await api.updateFinding(finding.id, { status: nextStatus });
      toast.success("Finding status updated");
      if (selectedRun) loadRuns(selectedRun.id);
    } catch {
      toast.error("Failed to update finding");
    }
  };

  const handleCompare = async () => {
    if (!selectedRun || !compareId) return;
    try {
      const diff = await api.compareRuns(compareId, selectedRun.id);
      setCompareChanges(diff.changes);
    } catch {
      toast.error("Failed to compare runs");
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl md:text-3xl font-extrabold tracking-tight flex items-center gap-2">
            <Activity className="h-7 w-7 text-amber-500" />
            Test Runs & Findings Triage
          </h1>
          <p className="text-sm text-muted-foreground mt-1">
            Inspect execution coverage, defect remediation, run comparisons, and export reports.
          </p>
        </div>
        <Button variant="outline" size="sm" onClick={() => loadRuns(selectedRun?.id)}>
          <RefreshCw className="h-4 w-4 mr-1.5" />
          Refresh
        </Button>
      </div>

      <div className="grid gap-6 lg:grid-cols-12">
        {/* Runs List */}
        <Card className="lg:col-span-4 h-fit">
          <CardHeader className="pb-3">
            <CardTitle className="text-base">Run History ({runs.length})</CardTitle>
            <CardDescription>Select a run to view detailed evidence</CardDescription>
          </CardHeader>
          <CardContent className="space-y-2 max-h-[650px] overflow-y-auto">
            {runs.length === 0 ? (
              <p className="text-xs text-muted-foreground py-6 text-center">No runs recorded yet.</p>
            ) : (
              runs.map((r) => (
                <button
                  key={r.id}
                  onClick={() => loadRuns(r.id)}
                  className={`w-full text-left p-3 rounded-xl border transition-all ${
                    selectedRun?.id === r.id
                      ? "border-indigo-500 bg-indigo-500/10 shadow-sm"
                      : "hover:bg-muted/50"
                  }`}
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-semibold text-xs truncate">{r.target_url}</span>
                    <span className="text-[10px] uppercase font-bold px-2 py-0.5 rounded-full bg-muted">
                      {r.status}
                    </span>
                  </div>
                  <div className="flex items-center justify-between text-[11px] text-muted-foreground mt-1.5">
                    <span>
                      ✓ {r.passed_count} · ✕ {r.failed_count} · ⊘ {r.blocked_count}
                    </span>
                    <span>{r.pass_rate_percent}% pass</span>
                  </div>
                </button>
              ))
            )}
          </CardContent>
        </Card>

        {/* Run Detail */}
        <div className="lg:col-span-8 space-y-5">
          {!selectedRun ? (
            <Card>
              <CardContent className="py-16 text-center text-muted-foreground">
                Select a test run from the left panel or launch a new audit from the Dashboard.
              </CardContent>
            </Card>
          ) : (
            <>
              <Card className="border-t-4 border-t-indigo-500">
                <CardHeader className="flex flex-wrap flex-row items-start justify-between gap-4">
                  <div>
                    <CardTitle className="text-lg">{selectedRun.target_url}</CardTitle>
                    <CardDescription className="font-mono text-xs mt-1">
                      Run ID: {selectedRun.id} · Status: {selectedRun.status.toUpperCase()} ({selectedRun.progress_percent}%)
                    </CardDescription>
                  </div>
                  <div className="flex flex-wrap gap-1.5">
                    {["queued", "running"].includes(selectedRun.status) && (
                      <Button size="sm" variant="destructive" onClick={() => handleCancel(selectedRun.id)}>
                        <OctagonX className="h-3.5 w-3.5 mr-1" />
                        Emergency Stop
                      </Button>
                    )}
                    {(["pdf", "html", "markdown", "csv", "json"] as const).map((fmt) => (
                      <a key={fmt} href={api.getReportDownloadUrl(selectedRun.id, fmt)} target="_blank" rel="noreferrer">
                        <Button size="sm" variant="outline" className="h-8 text-xs uppercase">
                          <Download className="h-3 w-3 mr-1" />
                          {fmt}
                        </Button>
                      </a>
                    ))}
                  </div>
                </CardHeader>
                <CardContent>
                  <div className="grid grid-cols-3 sm:grid-cols-6 gap-2.5 text-center">
                    <div className="rounded-lg bg-muted/60 p-2.5">
                      <div className="text-lg font-bold">{selectedRun.total_tests}</div>
                      <div className="text-[11px] text-muted-foreground">Selected</div>
                    </div>
                    <div className="rounded-lg bg-indigo-500/10 p-2.5">
                      <div className="text-lg font-bold text-indigo-600">{selectedRun.executed_count}</div>
                      <div className="text-[11px] text-muted-foreground">Executed</div>
                    </div>
                    <div className="rounded-lg bg-emerald-500/10 p-2.5">
                      <div className="text-lg font-bold text-emerald-600">{selectedRun.passed_count}</div>
                      <div className="text-[11px] text-muted-foreground">Passed</div>
                    </div>
                    <div className="rounded-lg bg-rose-500/10 p-2.5">
                      <div className="text-lg font-bold text-rose-600">{selectedRun.failed_count}</div>
                      <div className="text-[11px] text-muted-foreground">Failed</div>
                    </div>
                    <div className="rounded-lg bg-amber-500/10 p-2.5">
                      <div className="text-lg font-bold text-amber-600">{selectedRun.blocked_count}</div>
                      <div className="text-[11px] text-muted-foreground">Blocked</div>
                    </div>
                    <div className="rounded-lg bg-slate-500/10 p-2.5">
                      <div className="text-lg font-bold text-slate-600 dark:text-slate-300">{selectedRun.skipped_count}</div>
                      <div className="text-[11px] text-muted-foreground">Skipped</div>
                    </div>
                  </div>
                </CardContent>
              </Card>

              {/* Detail Tabs */}
              <div className="flex gap-2">
                <Button
                  size="sm"
                  variant={tab === "executions" ? "default" : "outline"}
                  onClick={() => setTab("executions")}
                >
                  <CheckCircle2 className="h-3.5 w-3.5 mr-1.5" />
                  Executions ({selectedRun.executions?.length || 0})
                </Button>
                <Button
                  size="sm"
                  variant={tab === "findings" ? "default" : "outline"}
                  onClick={() => setTab("findings")}
                >
                  <Bug className="h-3.5 w-3.5 mr-1.5" />
                  Findings ({selectedRun.findings?.length || 0})
                </Button>
                <Button
                  size="sm"
                  variant={tab === "compare" ? "default" : "outline"}
                  onClick={() => setTab("compare")}
                >
                  <GitCompare className="h-3.5 w-3.5 mr-1.5" />
                  Compare Runs
                </Button>
              </div>

              {tab === "executions" && (
                <Card>
                  <CardContent className="p-0 overflow-x-auto">
                    <table className="w-full text-sm">
                      <thead>
                        <tr className="border-b bg-muted/40 text-xs text-muted-foreground">
                          <th className="p-3 text-left">#</th>
                          <th className="p-3 text-left">Test</th>
                          <th className="p-3 text-left">Status</th>
                          <th className="p-3 text-left">Score</th>
                          <th className="p-3 text-left">Tool / Notes</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y">
                        {(selectedRun.executions || []).map((ex) => (
                          <tr key={ex.id} className="hover:bg-muted/30">
                            <td className="p-3 font-mono text-xs">{ex.checklist_number}</td>
                            <td className="p-3">
                              <div className="font-medium">{ex.test_name}</div>
                              <div className="text-[11px] text-muted-foreground capitalize">{ex.category}</div>
                            </td>
                            <td className="p-3">
                              <span
                                className={`px-2 py-0.5 rounded-full text-[11px] font-semibold uppercase ${
                                  EXEC_BADGE[ex.status] || ""
                                }`}
                              >
                                {ex.status}
                              </span>
                            </td>
                            <td className="p-3 font-mono text-xs">{ex.score ?? "—"}</td>
                            <td className="p-3 text-xs text-muted-foreground">
                              <div className="font-medium text-foreground">{ex.tool_version}</div>
                              {ex.error_message && <div className="text-[11px] text-amber-600">{ex.error_message}</div>}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </CardContent>
                </Card>
              )}

              {tab === "findings" && (
                <div className="space-y-3">
                  {!selectedRun.findings?.length ? (
                    <Card>
                      <CardContent className="py-10 text-center text-sm text-muted-foreground">
                        No defects reported for this run.
                      </CardContent>
                    </Card>
                  ) : (
                    selectedRun.findings.map((f) => (
                      <Card key={f.id} className="border-l-4 border-l-rose-500">
                        <CardContent className="p-4 space-y-2">
                          <div className="flex flex-wrap items-center justify-between gap-2">
                            <div className="flex items-center gap-2">
                              <span className={`px-2 py-0.5 rounded-full text-[10px] font-bold uppercase ${SEV_BADGE[f.severity] || ""}`}>
                                {f.severity}
                              </span>
                              <span className="font-semibold text-sm">{f.title}</span>
                            </div>
                            <select
                              value={f.status}
                              onChange={(e) => handleFindingStatus(f, e.target.value)}
                              aria-label="Finding status"
                              className="h-7 rounded-md border bg-background px-2 text-xs font-medium"
                            >
                              <option value="open">Open</option>
                              <option value="in_progress">In Progress</option>
                              <option value="resolved">Resolved</option>
                              <option value="false_positive">False Positive</option>
                              <option value="wont_fix">Won&apos;t Fix</option>
                            </select>
                          </div>
                          <p className="text-xs text-muted-foreground">{f.description}</p>
                          {f.recommended_fix && (
                            <p className="text-xs bg-emerald-500/10 text-emerald-700 dark:text-emerald-300 p-2 rounded-lg">
                              <strong>Recommended Fix:</strong> {f.recommended_fix}
                            </p>
                          )}
                        </CardContent>
                      </Card>
                    ))
                  )}
                </div>
              )}

              {tab === "compare" && (
                <Card>
                  <CardHeader>
                    <CardTitle className="text-base">Compare with Baseline Run</CardTitle>
                    <CardDescription>Detect regressions or newly resolved tests across runs</CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    <div className="flex gap-2">
                      <select
                        value={compareId}
                        onChange={(e) => setCompareId(e.target.value)}
                        className="flex-1 h-9 rounded-md border bg-background px-3 text-sm"
                      >
                        <option value="">Select baseline run...</option>
                        {runs
                          .filter((r) => r.id !== selectedRun.id)
                          .map((r) => (
                            <option key={r.id} value={r.id}>
                              {r.target_url} ({r.id.slice(0, 8)} — {r.passed_count} passed / {r.failed_count} failed)
                            </option>
                          ))}
                      </select>
                      <Button size="sm" onClick={handleCompare} disabled={!compareId}>
                        Compare
                      </Button>
                    </div>
                    {compareChanges.length === 0 ? (
                      <p className="text-xs text-muted-foreground">No status differences found (or select a baseline run).</p>
                    ) : (
                      <div className="divide-y border rounded-lg">
                        {compareChanges.map((c) => (
                          <div key={c.test_definition_id} className="p-2.5 flex items-center justify-between text-xs">
                            <span className="font-medium">{c.test_name}</span>
                            <span>
                              <span className="text-muted-foreground">{c.baseline_status}</span> →{" "}
                              <span className="font-bold text-indigo-600">{c.current_status}</span>
                            </span>
                          </div>
                        ))}
                      </div>
                    )}
                  </CardContent>
                </Card>
              )}
            </>
          )}
        </div>
      </div>
    </div>
  );
}

export default function RunsPage() {
  return (
    <DashboardLayout>
      <Suspense fallback={<div className="py-12 text-center text-muted-foreground">Loading runs...</div>}>
        <RunsContent />
      </Suspense>
    </DashboardLayout>
  );
}
