"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { toast } from "sonner";
import {
  Activity,
  AlertTriangle,
  ArrowRight,
  Bug,
  CheckCircle2,
  Download,
  FolderKanban,
  Globe,
  Play,
  ShieldCheck,
  Sparkles,
  Zap,
} from "lucide-react";

import { DashboardLayout } from "@/components/dashboard-layout";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { api, DashboardSummary, TestProfile } from "@/lib/api";

const STATUS_BADGE: Record<string, string> = {
  completed: "bg-emerald-500/15 text-emerald-700 dark:text-emerald-300 border-emerald-500/30",
  running: "bg-sky-500/15 text-sky-700 dark:text-sky-300 border-sky-500/30 animate-pulse",
  queued: "bg-amber-500/15 text-amber-700 dark:text-amber-300 border-amber-500/30",
  failed: "bg-rose-500/15 text-rose-700 dark:text-rose-300 border-rose-500/30",
  cancelled: "bg-slate-500/15 text-slate-700 dark:text-slate-300 border-slate-500/30",
};

export default function DashboardPage() {
  const router = useRouter();
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [profiles, setProfiles] = useState<TestProfile[]>([]);
  const [targetUrl, setTargetUrl] = useState("https://example.com");
  const [selectedProfileId, setSelectedProfileId] = useState<number | undefined>(undefined);
  const [authorized, setAuthorized] = useState(true);
  const [approved, setApproved] = useState(false);
  const [scanning, setScanning] = useState(false);

  const loadData = async () => {
    try {
      const [sum, profs] = await Promise.all([api.getDashboardSummary(), api.getProfiles()]);
      setSummary(sum);
      setProfiles(profs);
      if (profs.length > 0 && !selectedProfileId) {
        setSelectedProfileId(profs[0].id);
      }
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    loadData();
    const timer = setInterval(loadData, 5000);
    return () => clearInterval(timer);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleQuickScan = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!targetUrl.trim()) {
      toast.error("Please enter a valid website URL.");
      return;
    }
    if (!authorized) {
      toast.error("You must confirm authorization to scan this target.");
      return;
    }
    setScanning(true);
    try {
      const run = await api.createRun({
        target_url: targetUrl.trim(),
        profile_id: selectedProfileId,
        authorized,
        approved,
      });
      toast.success(`Audit started for ${run.target_url}`);
      router.push(`/runs?id=${run.id}`);
    } catch (err) {
      toast.error(err instanceof Error ? err.message : "Failed to start scan");
    } finally {
      setScanning(false);
    }
  };

  const sev = summary?.severity_breakdown || {};
  const totalSev = Object.values(sev).reduce((a, b) => a + b, 0);

  return (
    <DashboardLayout>
      <div className="space-y-6">
        {/* Hero Quick Scan Banner */}
        <div className="relative overflow-hidden rounded-2xl bg-gradient-to-br from-indigo-600 via-violet-600 to-fuchsia-600 p-6 md:p-8 text-white shadow-xl shadow-indigo-500/20">
          <div className="absolute -right-12 -top-12 h-52 w-52 rounded-full bg-white/10 blur-2xl" />
          <div className="absolute -left-12 -bottom-12 h-52 w-52 rounded-full bg-emerald-400/15 blur-2xl" />

          <div className="relative z-10 grid gap-6 lg:grid-cols-12 items-center">
            <div className="lg:col-span-6 space-y-2">
              <div className="inline-flex items-center gap-1.5 rounded-full bg-white/15 px-3 py-1 text-xs font-semibold backdrop-blur-sm">
                <Sparkles className="h-3.5 w-3.5 text-amber-300" />
                Universal Website Testing Platform
              </div>
              <h1 className="text-2xl md:text-3xl font-extrabold tracking-tight">
                Quality, Security & SEO Audits in One Studio
              </h1>
              <p className="text-sm text-indigo-100 max-w-xl">
                Launch deterministic public URL audits across 73 checklist categories with SSRF safety gates,
                live execution tracking, and instant PDF/HTML/CSV reports.
              </p>
            </div>

            <form
              onSubmit={handleQuickScan}
              className="lg:col-span-6 rounded-xl bg-white/10 backdrop-blur-md border border-white/20 p-4 space-y-3"
            >
              <div className="grid gap-2 sm:grid-cols-12">
                <div className="sm:col-span-7">
                  <label htmlFor="quick-url" className="text-[11px] font-medium text-indigo-100 block mb-1">
                    Target Website URL
                  </label>
                  <Input
                    id="quick-url"
                    type="url"
                    required
                    value={targetUrl}
                    onChange={(e) => setTargetUrl(e.target.value)}
                    placeholder="https://example.com"
                    className="bg-white/95 text-slate-900 border-0 h-10"
                  />
                </div>
                <div className="sm:col-span-5">
                  <label htmlFor="quick-profile" className="text-[11px] font-medium text-indigo-100 block mb-1">
                    Audit Profile
                  </label>
                  <select
                    id="quick-profile"
                    value={selectedProfileId ?? ""}
                    onChange={(e) => setSelectedProfileId(Number(e.target.value))}
                    className="w-full h-10 rounded-md bg-white/95 text-slate-900 px-3 text-sm font-medium focus:outline-none"
                  >
                    {profiles.map((p) => (
                      <option key={p.id} value={p.id}>
                        {p.name} ({p.coverage})
                      </option>
                    ))}
                  </select>
                </div>
              </div>

              <div className="flex flex-wrap items-center justify-between gap-3 pt-1">
                <div className="flex flex-wrap items-center gap-4 text-xs text-indigo-100">
                  <label className="flex items-center gap-1.5 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={authorized}
                      onChange={(e) => setAuthorized(e.target.checked)}
                      className="rounded accent-emerald-400"
                    />
                    I am authorized to test this target
                  </label>
                  <label className="flex items-center gap-1.5 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={approved}
                      onChange={(e) => setApproved(e.target.checked)}
                      className="rounded accent-amber-400"
                    />
                    Approve active/high-risk checks
                  </label>
                </div>
                <Button
                  type="submit"
                  disabled={scanning}
                  className="bg-emerald-400 hover:bg-emerald-300 text-slate-950 font-bold shadow-lg shadow-emerald-500/25"
                >
                  <Play className="h-4 w-4 mr-1.5" />
                  {scanning ? "Launching..." : "Launch Audit"}
                </Button>
              </div>
            </form>
          </div>
        </div>

        {/* Colorful KPI Cards */}
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <Card className="border-t-4 border-t-sky-500 shadow-sm hover:shadow-md transition-shadow">
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <CardTitle className="text-sm font-medium text-muted-foreground">Active Projects</CardTitle>
              <div className="p-2 rounded-lg bg-sky-500/15 text-sky-600 dark:text-sky-400">
                <FolderKanban className="h-4 w-4" />
              </div>
            </CardHeader>
            <CardContent>
              <div className="text-3xl font-extrabold">{summary?.projects_count ?? "—"}</div>
              <p className="text-xs text-muted-foreground mt-1">
                {summary?.websites_count ?? 0} registered websites
              </p>
            </CardContent>
          </Card>

          <Card className="border-t-4 border-t-emerald-500 shadow-sm hover:shadow-md transition-shadow">
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <CardTitle className="text-sm font-medium text-muted-foreground">Test Catalogue</CardTitle>
              <div className="p-2 rounded-lg bg-emerald-500/15 text-emerald-600 dark:text-emerald-400">
                <ShieldCheck className="h-4 w-4" />
              </div>
            </CardHeader>
            <CardContent>
              <div className="text-3xl font-extrabold">{summary?.total_tests_catalogued ?? 73}</div>
              <p className="text-xs text-muted-foreground mt-1">All 73 checklist items mapped</p>
            </CardContent>
          </Card>

          <Card className="border-t-4 border-t-rose-500 shadow-sm hover:shadow-md transition-shadow">
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <CardTitle className="text-sm font-medium text-muted-foreground">Open Findings</CardTitle>
              <div className="p-2 rounded-lg bg-rose-500/15 text-rose-600 dark:text-rose-400">
                <Bug className="h-4 w-4" />
              </div>
            </CardHeader>
            <CardContent>
              <div className="text-3xl font-extrabold text-rose-600 dark:text-rose-400">
                {summary?.open_issues ?? 0}
              </div>
              <p className="text-xs text-muted-foreground mt-1">
                {sev.critical || 0} critical · {sev.high || 0} high
              </p>
            </CardContent>
          </Card>

          <Card className="border-t-4 border-t-violet-500 shadow-sm hover:shadow-md transition-shadow">
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <CardTitle className="text-sm font-medium text-muted-foreground">Executed Pass Rate</CardTitle>
              <div className="p-2 rounded-lg bg-violet-500/15 text-violet-600 dark:text-violet-400">
                <Zap className="h-4 w-4" />
              </div>
            </CardHeader>
            <CardContent>
              <div className="text-3xl font-extrabold text-violet-600 dark:text-violet-400">
                {summary?.avg_pass_rate_percent ?? 0}%
              </div>
              <p className="text-xs text-muted-foreground mt-1">
                Across {summary?.total_runs ?? 0} total runs (unexecuted excluded)
              </p>
            </CardContent>
          </Card>
        </div>

        {/* Severity Distribution + Quick Profiles */}
        <div className="grid gap-6 lg:grid-cols-12">
          <Card className="lg:col-span-5">
            <CardHeader>
              <CardTitle className="text-base flex items-center gap-2">
                <AlertTriangle className="h-4 w-4 text-amber-500" />
                Open Findings by Severity
              </CardTitle>
              <CardDescription>Real defects detected across executed scans</CardDescription>
            </CardHeader>
            <CardContent className="space-y-3">
              {[
                { key: "critical", label: "Critical", color: "bg-rose-600" },
                { key: "high", label: "High", color: "bg-orange-500" },
                { key: "medium", label: "Medium", color: "bg-amber-400" },
                { key: "low", label: "Low", color: "bg-sky-500" },
                { key: "informational", label: "Informational", color: "bg-slate-400" },
              ].map((item) => {
                const count = sev[item.key] || 0;
                const pct = totalSev > 0 ? Math.round((count / totalSev) * 100) : 0;
                return (
                  <div key={item.key} className="space-y-1">
                    <div className="flex justify-between text-xs font-medium">
                      <span>{item.label}</span>
                      <span className="text-muted-foreground">
                        {count} ({pct}%)
                      </span>
                    </div>
                    <div className="h-2 rounded-full bg-muted overflow-hidden">
                      <div className={`h-full rounded-full ${item.color} transition-all`} style={{ width: `${pct}%` }} />
                    </div>
                  </div>
                );
              })}
            </CardContent>
          </Card>

          <Card className="lg:col-span-7">
            <CardHeader className="flex flex-row items-center justify-between">
              <div>
                <CardTitle className="text-base flex items-center gap-2">
                  <Activity className="h-4 w-4 text-indigo-500" />
                  Recent Test Runs
                </CardTitle>
                <CardDescription>Click any run to inspect per-test results or export PDF</CardDescription>
              </div>
              <Link href="/runs">
                <Button variant="outline" size="sm">
                  View All <ArrowRight className="ml-1 h-3.5 w-3.5" />
                </Button>
              </Link>
            </CardHeader>
            <CardContent>
              {!summary?.recent_runs?.length ? (
                <div className="text-center py-10 text-sm text-muted-foreground">
                  No test runs yet. Launch your first audit above!
                </div>
              ) : (
                <div className="overflow-x-auto">
                  <table className="w-full text-sm">
                    <thead>
                      <tr className="border-b text-xs text-muted-foreground">
                        <th className="text-left py-2 font-medium">Target</th>
                        <th className="text-left py-2 font-medium">Status</th>
                        <th className="text-center py-2 font-medium">Pass / Fail / Blk</th>
                        <th className="text-right py-2 font-medium">Actions</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y">
                      {summary.recent_runs.slice(0, 6).map((run) => (
                        <tr key={run.id} className="hover:bg-muted/40">
                          <td className="py-2.5 pr-3">
                            <div className="font-medium flex items-center gap-1.5 truncate max-w-[200px]">
                              <Globe className="h-3.5 w-3.5 text-indigo-500 shrink-0" />
                              {run.target_url}
                            </div>
                          </td>
                          <td className="py-2.5">
                            <span
                              className={`inline-flex items-center px-2 py-0.5 rounded-full text-[11px] font-semibold border ${
                                STATUS_BADGE[run.status] || STATUS_BADGE.queued
                              }`}
                            >
                              {run.status}
                            </span>
                          </td>
                          <td className="py-2.5 text-center text-xs font-mono">
                            <span className="text-emerald-600 font-semibold">{run.passed_count}</span> /{" "}
                            <span className="text-rose-600 font-semibold">{run.failed_count}</span> /{" "}
                            <span className="text-amber-600 font-semibold">{run.blocked_count}</span>
                          </td>
                          <td className="py-2.5 text-right space-x-1">
                            <Link href={`/runs?id=${run.id}`}>
                              <Button size="sm" variant="ghost" className="h-7 px-2 text-xs">
                                Inspect
                              </Button>
                            </Link>
                            <a href={api.getReportDownloadUrl(run.id, "pdf")} target="_blank" rel="noreferrer">
                              <Button size="sm" variant="outline" className="h-7 px-2 text-xs">
                                <Download className="h-3 w-3 mr-1" />
                                PDF
                              </Button>
                            </a>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </CardContent>
          </Card>
        </div>

        {/* Audit Profiles Strip */}
        <Card>
          <CardHeader className="flex flex-row items-center justify-between">
            <div>
              <CardTitle className="text-base flex items-center gap-2">
                <CheckCircle2 className="h-4 w-4 text-emerald-500" />
                Ready-to-Use Audit Profiles ({profiles.length})
              </CardTitle>
              <CardDescription>Curated test suites aligned to website type and risk policy</CardDescription>
            </div>
            <Link href="/tests">
              <Button variant="outline" size="sm">
                Explore 73 Tests <ArrowRight className="ml-1 h-3.5 w-3.5" />
              </Button>
            </Link>
          </CardHeader>
          <CardContent>
            <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-5">
              {profiles.slice(0, 5).map((p) => (
                <div
                  key={p.id}
                  className="rounded-xl border p-3.5 bg-gradient-to-b from-card to-muted/30 hover:border-indigo-500/40 transition-all"
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-semibold text-sm line-clamp-1">{p.name}</span>
                    <span className="text-[11px] font-bold px-2 py-0.5 rounded-full bg-indigo-500/15 text-indigo-600 dark:text-indigo-300">
                      {p.coverage}
                    </span>
                  </div>
                  <p className="text-xs text-muted-foreground mt-1.5 line-clamp-2">{p.description}</p>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>
    </DashboardLayout>
  );
}
