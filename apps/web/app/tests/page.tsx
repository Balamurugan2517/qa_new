"use client";

import { useEffect, useMemo, useState } from "react";
import { useRouter } from "next/navigation";
import { toast } from "sonner";
import { CheckSquare, Filter, Lock, Play, Search, ShieldAlert, Sparkles } from "lucide-react";

import { DashboardLayout } from "@/components/dashboard-layout";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { api, TestDefinition, TestProfile } from "@/lib/api";

const CATEGORY_COLORS: Record<string, string> = {
  functional: "bg-indigo-500/15 text-indigo-700 dark:text-indigo-300 border-indigo-500/30",
  ui: "bg-sky-500/15 text-sky-700 dark:text-sky-300 border-sky-500/30",
  performance: "bg-amber-500/15 text-amber-700 dark:text-amber-300 border-amber-500/30",
  security: "bg-rose-500/15 text-rose-700 dark:text-rose-300 border-rose-500/30",
  seo: "bg-emerald-500/15 text-emerald-700 dark:text-emerald-300 border-emerald-500/30",
  accessibility: "bg-violet-500/15 text-violet-700 dark:text-violet-300 border-violet-500/30",
  reliability: "bg-teal-500/15 text-teal-700 dark:text-teal-300 border-teal-500/30",
};

const ACCESS_LABELS: Record<string, { label: string; cls: string }> = {
  public_url: { label: "Public URL", cls: "bg-emerald-500/15 text-emerald-700 dark:text-emerald-300" },
  authenticated: { label: "Requires Login", cls: "bg-amber-500/15 text-amber-700 dark:text-amber-300" },
  api: { label: "API Spec", cls: "bg-sky-500/15 text-sky-700 dark:text-sky-300" },
  source_code: { label: "Source Repo", cls: "bg-purple-500/15 text-purple-700 dark:text-purple-300" },
  infrastructure: { label: "Infra Access", cls: "bg-slate-500/15 text-slate-700 dark:text-slate-300" },
  controlled_active: { label: "Active / Approval", cls: "bg-rose-500/15 text-rose-700 dark:text-rose-300" },
};

export default function TestsCataloguePage() {
  const router = useRouter();
  const [definitions, setDefinitions] = useState<TestDefinition[]>([]);
  const [profiles, setProfiles] = useState<TestProfile[]>([]);
  const [category, setCategory] = useState("all");
  const [accessMode, setAccessMode] = useState("all");
  const [search, setSearch] = useState("");
  const [selectedIds, setSelectedIds] = useState<number[]>([]);
  const [targetUrl, setTargetUrl] = useState("https://example.com");
  const [approved, setApproved] = useState(false);
  const [launching, setLaunching] = useState(false);

  useEffect(() => {
    Promise.all([api.getDefinitions(), api.getProfiles()])
      .then(([defs, profs]) => {
        setDefinitions(defs);
        setProfiles(profs);
      })
      .catch(() => toast.error("Failed to load test catalogue"));
  }, []);

  const filtered = useMemo(() => {
    return definitions.filter((d) => {
      if (category !== "all" && d.category !== category) return false;
      if (accessMode !== "all" && d.access_mode !== accessMode) return false;
      if (search.trim()) {
        const s = search.toLowerCase();
        if (
          !d.name.toLowerCase().includes(s) &&
          !(d.description || "").toLowerCase().includes(s) &&
          !d.code.toLowerCase().includes(s) &&
          !(d.tool_name || "").toLowerCase().includes(s)
        ) {
          return false;
        }
      }
      return true;
    });
  }, [definitions, category, accessMode, search]);

  const toggleId = (id: number) => {
    setSelectedIds((prev) => (prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]));
  };

  const applyProfile = (profile: TestProfile) => {
    setSelectedIds(profile.test_ids || []);
    toast.success(`Selected "${profile.name}" (${profile.coverage} tests)`);
  };

  const launchCustomRun = async () => {
    if (!targetUrl.trim()) {
      toast.error("Enter a target URL first");
      return;
    }
    if (selectedIds.length === 0) {
      toast.error("Select at least one test or profile");
      return;
    }
    setLaunching(true);
    try {
      const run = await api.createRun({
        target_url: targetUrl.trim(),
        test_ids: selectedIds,
        authorized: true,
        approved,
      });
      toast.success(`Started run with ${selectedIds.length} tests`);
      router.push(`/runs?id=${run.id}`);
    } catch (err) {
      toast.error(err instanceof Error ? err.message : "Failed to launch run");
    } finally {
      setLaunching(false);
    }
  };

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl md:text-3xl font-extrabold tracking-tight flex items-center gap-2">
              <CheckSquare className="h-7 w-7 text-emerald-500" />
              73-Point Website Testing Catalogue
            </h1>
            <p className="text-sm text-muted-foreground mt-1">
              Every checklist category from S.No. 1–73 with access prerequisites, tools, and safety gates.
            </p>
          </div>
        </div>

        {/* Predefined Profiles */}
        <Card className="border-indigo-500/20 bg-gradient-to-r from-indigo-500/5 via-violet-500/5 to-emerald-500/5">
          <CardHeader className="pb-3">
            <CardTitle className="text-base flex items-center gap-2">
              <Sparkles className="h-4 w-4 text-indigo-500" />
              Audit Profiles ({profiles.length}) — Click to Select Tests
            </CardTitle>
            <CardDescription>Profiles never silently enable active or high-risk tests without approval</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="flex flex-wrap gap-2">
              {profiles.map((p) => (
                <button
                  key={p.id}
                  onClick={() => applyProfile(p)}
                  className="px-3 py-1.5 rounded-xl border bg-card hover:border-indigo-500 hover:bg-indigo-500/10 text-xs font-semibold transition-all flex items-center gap-2"
                >
                  <span>{p.name}</span>
                  <span className="px-1.5 py-0.5 rounded-full bg-indigo-500/15 text-indigo-600 dark:text-indigo-300 text-[10px]">
                    {p.coverage}
                  </span>
                </button>
              ))}
            </div>
          </CardContent>
        </Card>

        {/* Custom Run Bar */}
        <Card className="sticky top-2 z-20 shadow-md border-emerald-500/30 bg-card/95 backdrop-blur-md">
          <CardContent className="py-3.5 flex flex-wrap items-center justify-between gap-3">
            <div className="flex flex-wrap items-center gap-3 flex-1">
              <Input
                type="url"
                value={targetUrl}
                onChange={(e) => setTargetUrl(e.target.value)}
                placeholder="https://example.com"
                className="max-w-xs h-9"
              />
              <label className="flex items-center gap-1.5 text-xs font-medium cursor-pointer">
                <input
                  type="checkbox"
                  checked={approved}
                  onChange={(e) => setApproved(e.target.checked)}
                  className="rounded accent-amber-500"
                />
                Approve active/high-risk tests
              </label>
              <span className="text-xs font-semibold px-2.5 py-1 rounded-full bg-emerald-500/15 text-emerald-700 dark:text-emerald-300">
                {selectedIds.length} selected
              </span>
            </div>
            <div className="flex items-center gap-2">
              {selectedIds.length > 0 && (
                <Button size="sm" variant="ghost" onClick={() => setSelectedIds([])}>
                  Clear
                </Button>
              )}
              <Button
                size="sm"
                onClick={launchCustomRun}
                disabled={launching || selectedIds.length === 0}
                className="bg-gradient-to-r from-emerald-500 to-teal-600 text-white"
              >
                <Play className="h-3.5 w-3.5 mr-1.5" />
                {launching ? "Starting..." : "Run Selected Tests"}
              </Button>
            </div>
          </CardContent>
        </Card>

        {/* Search & Filters */}
        <div className="flex flex-wrap items-center gap-3">
          <div className="relative flex-1 min-w-[220px]">
            <Search className="h-4 w-4 absolute left-3 top-2.5 text-muted-foreground" />
            <Input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search by S.No., test name, or tool (Playwright, ZAP, Lighthouse...)"
              className="pl-9 h-9"
            />
          </div>
          <div className="flex items-center gap-2">
            <Filter className="h-4 w-4 text-muted-foreground" />
            <select
              value={accessMode}
              onChange={(e) => setAccessMode(e.target.value)}
              aria-label="Filter by access mode"
              className="h-9 rounded-md border bg-card px-3 text-xs font-medium"
            >
              <option value="all">All Access Modes</option>
              <option value="public_url">Public URL</option>
              <option value="authenticated">Authenticated</option>
              <option value="api">API Spec</option>
              <option value="source_code">Source Code</option>
              <option value="infrastructure">Infrastructure</option>
              <option value="controlled_active">Controlled Active</option>
            </select>
          </div>
        </div>

        {/* Category Tabs */}
        <div className="flex flex-wrap gap-2">
          {["all", "functional", "ui", "performance", "security", "seo", "accessibility", "reliability"].map((cat) => (
            <button
              key={cat}
              onClick={() => setCategory(cat)}
              className={`px-3 py-1.5 rounded-full text-xs font-semibold capitalize transition-all border ${
                category === cat
                  ? "bg-indigo-600 text-white border-indigo-600 shadow-sm"
                  : "bg-card text-muted-foreground hover:text-foreground"
              }`}
            >
              {cat}
            </button>
          ))}
        </div>

        {/* Catalogue Table */}
        <Card>
          <CardContent className="p-0">
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b bg-muted/40 text-xs text-muted-foreground">
                    <th className="p-3 text-left w-10">Pick</th>
                    <th className="p-3 text-left w-16">S.No</th>
                    <th className="p-3 text-left">Test Name & Description</th>
                    <th className="p-3 text-left">Category</th>
                    <th className="p-3 text-left">Access Mode</th>
                    <th className="p-3 text-left">Adapter / Tool</th>
                  </tr>
                </thead>
                <tbody className="divide-y">
                  {filtered.map((td) => {
                    const checked = selectedIds.includes(td.id);
                    const acc = ACCESS_LABELS[td.access_mode] || ACCESS_LABELS.public_url;
                    return (
                      <tr
                        key={td.id}
                        onClick={() => toggleId(td.id)}
                        className={`cursor-pointer transition-colors ${
                          checked ? "bg-indigo-500/10" : "hover:bg-muted/40"
                        }`}
                      >
                        <td className="p-3">
                          <input
                            type="checkbox"
                            checked={checked}
                            onChange={() => {}}
                            aria-label={`Select ${td.name}`}
                            className="rounded accent-indigo-600"
                          />
                        </td>
                        <td className="p-3 font-mono text-xs font-bold text-muted-foreground">
                          #{td.checklist_number}
                        </td>
                        <td className="p-3">
                          <div className="font-semibold flex items-center gap-2">
                            {td.name}
                            {td.requires_approval && (
                              <span title="Requires human approval" className="text-rose-500">
                                <ShieldAlert className="h-3.5 w-3.5" />
                              </span>
                            )}
                            {td.requires_auth && (
                              <span title="Requires credentials" className="text-amber-500">
                                <Lock className="h-3.5 w-3.5" />
                              </span>
                            )}
                          </div>
                          <div className="text-xs text-muted-foreground">{td.description}</div>
                        </td>
                        <td className="p-3">
                          <span
                            className={`px-2 py-0.5 rounded-full text-[11px] font-semibold border capitalize ${
                              CATEGORY_COLORS[td.category] || ""
                            }`}
                          >
                            {td.category}
                          </span>
                        </td>
                        <td className="p-3">
                          <span className={`px-2 py-0.5 rounded-full text-[11px] font-semibold ${acc.cls}`}>
                            {acc.label}
                          </span>
                        </td>
                        <td className="p-3 text-xs text-muted-foreground">{td.tool_name}</td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </CardContent>
        </Card>
      </div>
    </DashboardLayout>
  );
}
