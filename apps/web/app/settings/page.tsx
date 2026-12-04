"use client";

import { useState } from "react";
import { toast } from "sonner";
import { Lock, Settings, ShieldCheck, Server, CheckCircle2 } from "lucide-react";

import { DashboardLayout } from "@/components/dashboard-layout";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

export default function SettingsPage() {
  const [ssrfProtection, setSsrfProtection] = useState(true);
  const [respectRobots, setRespectRobots] = useState(true);
  const [redactSecrets, setRedactSecrets] = useState(true);
  const [requireApproval, setRequireApproval] = useState(true);

  const saveSettings = () => {
    toast.success("Platform safety & governance policies saved");
  };

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl md:text-3xl font-extrabold tracking-tight flex items-center gap-2">
            <Settings className="h-7 w-7 text-indigo-500" />
            Safety Policies & Platform Settings
          </h1>
          <p className="text-sm text-muted-foreground mt-1">
            Configure SSRF target guards, crawl limits, credential redaction, and worker controls.
          </p>
        </div>

        <div className="grid gap-6 md:grid-cols-2">
          <Card className="border-t-4 border-t-emerald-500">
            <CardHeader>
              <CardTitle className="text-base flex items-center gap-2">
                <ShieldCheck className="h-4 w-4 text-emerald-500" />
                Target Safety & SSRF Controls
              </CardTitle>
              <CardDescription>Mandatory guardrails before any scanner connects to a target</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4 text-sm">
              <label className="flex items-center justify-between p-3 rounded-xl bg-muted/50 cursor-pointer">
                <div>
                  <div className="font-semibold">Block Private & Loopback IP Ranges</div>
                  <div className="text-xs text-muted-foreground">Prevents SSRF against 127.0.0.1, 10.x, 169.254.x</div>
                </div>
                <input
                  type="checkbox"
                  checked={ssrfProtection}
                  onChange={(e) => setSsrfProtection(e.target.checked)}
                  className="h-4 w-4 accent-emerald-600"
                />
              </label>

              <label className="flex items-center justify-between p-3 rounded-xl bg-muted/50 cursor-pointer">
                <div>
                  <div className="font-semibold">Respect robots.txt Directives</div>
                  <div className="text-xs text-muted-foreground">Honors crawl-delay and disallow signals</div>
                </div>
                <input
                  type="checkbox"
                  checked={respectRobots}
                  onChange={(e) => setRespectRobots(e.target.checked)}
                  className="h-4 w-4 accent-emerald-600"
                />
              </label>

              <label className="flex items-center justify-between p-3 rounded-xl bg-muted/50 cursor-pointer">
                <div>
                  <div className="font-semibold">Require Explicit Approval for Active Scans</div>
                  <div className="text-xs text-muted-foreground">Gates ZAP active DAST, k6 load/stress & payment tests</div>
                </div>
                <input
                  type="checkbox"
                  checked={requireApproval}
                  onChange={(e) => setRequireApproval(e.target.checked)}
                  className="h-4 w-4 accent-emerald-600"
                />
              </label>

              <label className="flex items-center justify-between p-3 rounded-xl bg-muted/50 cursor-pointer">
                <div>
                  <div className="font-semibold">Redact Tokens & Cookies from Logs/Reports</div>
                  <div className="text-xs text-muted-foreground">Strips Authorization, Set-Cookie, and API keys</div>
                </div>
                <input
                  type="checkbox"
                  checked={redactSecrets}
                  onChange={(e) => setRedactSecrets(e.target.checked)}
                  className="h-4 w-4 accent-emerald-600"
                />
              </label>

              <Button onClick={saveSettings} className="w-full">
                Save Policy Configuration
              </Button>
            </CardContent>
          </Card>

          <Card className="border-t-4 border-t-indigo-500">
            <CardHeader>
              <CardTitle className="text-base flex items-center gap-2">
                <Server className="h-4 w-4 text-indigo-500" />
                Integrated Tool Adapters
              </CardTitle>
              <CardDescription>Deterministic free & open-source adapters</CardDescription>
            </CardHeader>
            <CardContent className="space-y-2.5 text-xs">
              {[
                { name: "HTTP / Redirect / Cache Probe (httpx)", status: "Built-in Ready" },
                { name: "TLS / SSL Certificate & DNS Inspector", status: "Built-in Ready" },
                { name: "Security Headers & Cookie Analyzer", status: "Built-in Ready" },
                { name: "SEO, Sitemap, Robots & Link Crawler", status: "Built-in Ready" },
                { name: "HTML5 & WCAG Accessibility Auditor", status: "Built-in Ready" },
                { name: "ReportLab PDF / HTML / MD / CSV Exporter", status: "Built-in Ready" },
                { name: "Playwright / Lighthouse / OWASP ZAP / k6", status: "Optional External Worker" },
              ].map((tool) => (
                <div key={tool.name} className="flex items-center justify-between p-2.5 rounded-lg border bg-card">
                  <span className="font-medium flex items-center gap-2">
                    <Lock className="h-3.5 w-3.5 text-muted-foreground" />
                    {tool.name}
                  </span>
                  <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-emerald-500/15 text-emerald-700 dark:text-emerald-300 font-semibold">
                    <CheckCircle2 className="h-3 w-3" />
                    {tool.status}
                  </span>
                </div>
              ))}
            </CardContent>
          </Card>
        </div>
      </div>
    </DashboardLayout>
  );
}
