"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { FileCode, FileJson, FileSpreadsheet, FileText, Globe, Printer } from "lucide-react";

import { DashboardLayout } from "@/components/dashboard-layout";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { api, TestRunItem } from "@/lib/api";

export default function ReportsPage() {
  const [runs, setRuns] = useState<TestRunItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .getRuns()
      .then(setRuns)
      .finally(() => setLoading(false));
  }, []);

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl md:text-3xl font-extrabold tracking-tight flex items-center gap-2">
              <FileText className="h-7 w-7 text-fuchsia-500" />
              Audit Reports & Exports
            </h1>
            <p className="text-sm text-muted-foreground mt-1">
              Download executive and technical reports in PDF, HTML, Markdown, CSV, or JSON.
            </p>
          </div>
          <Link href="/">
            <Button className="bg-gradient-to-r from-fuchsia-500 to-indigo-600 text-white">
              Run New Audit
            </Button>
          </Link>
        </div>

        {loading ? (
          <div className="py-12 text-center text-muted-foreground">Loading reports...</div>
        ) : runs.length === 0 ? (
          <Card>
            <CardHeader>
              <CardTitle>No Reports Yet</CardTitle>
              <CardDescription>Launch a website scan from the Dashboard to generate downloadable reports.</CardDescription>
            </CardHeader>
          </Card>
        ) : (
          <div className="grid gap-4">
            {runs.map((r) => (
              <Card key={r.id} className="border-l-4 border-l-fuchsia-500 hover:shadow-md transition-shadow">
                <CardContent className="p-5 flex flex-wrap items-center justify-between gap-4">
                  <div className="space-y-1">
                    <div className="font-bold text-base flex items-center gap-2">
                      <Globe className="h-4 w-4 text-fuchsia-500" />
                      {r.target_url}
                    </div>
                    <div className="text-xs text-muted-foreground font-mono">
                      Run {r.id.slice(0, 8)} · {r.environment} · {r.passed_count} passed / {r.failed_count} failed /{" "}
                      {r.blocked_count} blocked ({r.pass_rate_percent}% pass rate)
                    </div>
                  </div>

                  <div className="flex flex-wrap gap-2">
                    <a href={api.getReportDownloadUrl(r.id, "pdf")} target="_blank" rel="noreferrer">
                      <Button size="sm" className="bg-rose-600 hover:bg-rose-500 text-white">
                        <Printer className="h-3.5 w-3.5 mr-1.5" />
                        PDF
                      </Button>
                    </a>
                    <a href={api.getReportDownloadUrl(r.id, "html")} target="_blank" rel="noreferrer">
                      <Button size="sm" variant="outline">
                        <FileCode className="h-3.5 w-3.5 mr-1.5 text-sky-500" />
                        HTML
                      </Button>
                    </a>
                    <a href={api.getReportDownloadUrl(r.id, "markdown")} target="_blank" rel="noreferrer">
                      <Button size="sm" variant="outline">
                        <FileText className="h-3.5 w-3.5 mr-1.5 text-indigo-500" />
                        Markdown
                      </Button>
                    </a>
                    <a href={api.getReportDownloadUrl(r.id, "csv")} target="_blank" rel="noreferrer">
                      <Button size="sm" variant="outline">
                        <FileSpreadsheet className="h-3.5 w-3.5 mr-1.5 text-emerald-500" />
                        CSV Findings
                      </Button>
                    </a>
                    <a href={api.getReportDownloadUrl(r.id, "json")} target="_blank" rel="noreferrer">
                      <Button size="sm" variant="outline">
                        <FileJson className="h-3.5 w-3.5 mr-1.5 text-amber-500" />
                        JSON
                      </Button>
                    </a>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        )}
      </div>
    </DashboardLayout>
  );
}
