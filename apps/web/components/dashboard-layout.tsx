"use client";

import { ReactNode, useEffect, useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  Activity,
  BarChart3,
  CheckSquare,
  FileText,
  FolderKanban,
  Globe,
  Menu,
  Moon,
  Settings,
  ShieldCheck,
  Sparkles,
  Sun,
  X,
} from "lucide-react";
import { Button } from "@/components/ui/button";

const navItems = [
  { href: "/", label: "Dashboard", icon: BarChart3, accent: "from-indigo-500 to-violet-500" },
  { href: "/projects", label: "Projects", icon: FolderKanban, accent: "from-sky-500 to-cyan-500" },
  { href: "/tests", label: "73-Test Catalogue", icon: CheckSquare, accent: "from-emerald-500 to-teal-500" },
  { href: "/runs", label: "Runs & Findings", icon: Activity, accent: "from-amber-500 to-orange-500" },
  { href: "/reports", label: "Reports & PDF", icon: FileText, accent: "from-fuchsia-500 to-pink-500" },
  { href: "/settings", label: "Safety & Settings", icon: Settings, accent: "from-slate-500 to-zinc-600" },
];

export function DashboardLayout({ children }: { children: ReactNode }) {
  const pathname = usePathname();
  const [dark, setDark] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [apiHealthy, setApiHealthy] = useState<boolean | null>(null);

  useEffect(() => {
    const saved = localStorage.getItem("uwtp-theme");
    if (saved === "dark") {
      document.documentElement.classList.add("dark");
      setDark(true);
    }
    fetch("/api/v1/status")
      .then((r) => setApiHealthy(r.ok))
      .catch(() => setApiHealthy(false));
  }, []);

  const toggleTheme = () => {
    const next = !dark;
    setDark(next);
    document.documentElement.classList.toggle("dark", next);
    localStorage.setItem("uwtp-theme", next ? "dark" : "light");
  };

  const isActive = (href: string) => (href === "/" ? pathname === "/" : pathname?.startsWith(href));

  return (
    <div className="min-h-screen flex flex-col lg:flex-row">
      {/* Desktop Sidebar */}
      <aside className="hidden lg:flex lg:w-64 lg:flex-col lg:fixed lg:inset-y-0 border-r bg-card/90 backdrop-blur-md z-30">
        <div className="flex h-16 items-center gap-3 px-5 border-b">
          <div className="h-9 w-9 rounded-xl bg-gradient-to-br from-indigo-500 via-violet-500 to-fuchsia-500 flex items-center justify-center text-white shadow-md shadow-indigo-500/25">
            <ShieldCheck className="h-5 w-5" />
          </div>
          <div>
            <div className="font-bold text-base tracking-tight flex items-center gap-1.5">
              UWTP <span className="text-[10px] px-1.5 py-0.5 rounded-full bg-indigo-500/15 text-indigo-600 dark:text-indigo-300 font-semibold">v0.2</span>
            </div>
            <p className="text-[11px] text-muted-foreground">Universal QA Studio</p>
          </div>
        </div>

        <nav className="flex-1 px-3 py-4 space-y-1.5 overflow-y-auto">
          {navItems.map((item) => {
            const active = isActive(item.href);
            const Icon = item.icon;
            return (
              <Link
                key={item.href}
                href={item.href}
                className={`group flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-all ${
                  active
                    ? "bg-gradient-to-r from-indigo-500/15 via-violet-500/10 to-transparent text-indigo-700 dark:text-indigo-300 shadow-sm border border-indigo-500/20"
                    : "text-muted-foreground hover:bg-muted/70 hover:text-foreground"
                }`}
              >
                <span
                  className={`p-1.5 rounded-lg transition-all ${
                    active
                      ? `bg-gradient-to-br ${item.accent} text-white shadow-sm`
                      : "bg-muted text-muted-foreground group-hover:text-foreground"
                  }`}
                >
                  <Icon className="h-4 w-4" />
                </span>
                <span>{item.label}</span>
              </Link>
            );
          })}
        </nav>

        <div className="p-4 border-t space-y-3">
          <div className="rounded-xl p-3 bg-gradient-to-br from-indigo-500/10 via-fuchsia-500/10 to-emerald-500/10 border border-indigo-500/20">
            <div className="flex items-center gap-2 text-xs font-semibold text-indigo-700 dark:text-indigo-300">
              <Sparkles className="h-3.5 w-3.5" />
              73-Point Audit Engine
            </div>
            <p className="text-[11px] text-muted-foreground mt-1">
              Deterministic checks, SSRF safety gate & PDF reporting.
            </p>
          </div>
          <div className="flex items-center justify-between text-xs px-1">
            <span className="flex items-center gap-1.5 text-muted-foreground">
              <span
                className={`h-2 w-2 rounded-full ${
                  apiHealthy === true
                    ? "bg-emerald-500 animate-pulse"
                    : apiHealthy === false
                    ? "bg-rose-500"
                    : "bg-amber-400"
                }`}
              />
              {apiHealthy === true ? "API Online" : apiHealthy === false ? "API Offline" : "Checking API..."}
            </span>
            <button
              onClick={toggleTheme}
              aria-label="Toggle color theme"
              className="p-1.5 rounded-lg hover:bg-muted text-muted-foreground hover:text-foreground transition-colors"
            >
              {dark ? <Sun className="h-4 w-4 text-amber-400" /> : <Moon className="h-4 w-4 text-indigo-600" />}
            </button>
          </div>
        </div>
      </aside>

      {/* Mobile Header */}
      <header className="lg:hidden sticky top-0 z-30 flex h-14 items-center justify-between border-b bg-card/90 backdrop-blur-md px-4">
        <div className="flex items-center gap-2">
          <div className="h-8 w-8 rounded-lg bg-gradient-to-br from-indigo-500 to-fuchsia-500 flex items-center justify-center text-white">
            <Globe className="h-4 w-4" />
          </div>
          <span className="font-bold text-base">UWTP Studio</span>
        </div>
        <div className="flex items-center gap-2">
          <Button variant="ghost" size="sm" onClick={toggleTheme} aria-label="Toggle theme">
            {dark ? <Sun className="h-4 w-4 text-amber-400" /> : <Moon className="h-4 w-4" />}
          </Button>
          <Button variant="ghost" size="sm" onClick={() => setMobileOpen(!mobileOpen)} aria-label="Toggle menu">
            {mobileOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
          </Button>
        </div>
      </header>

      {mobileOpen && (
        <div className="lg:hidden border-b bg-card px-4 py-3 space-y-1">
          {navItems.map((item) => {
            const Icon = item.icon;
            return (
              <Link
                key={item.href}
                href={item.href}
                onClick={() => setMobileOpen(false)}
                className={`flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium ${
                  isActive(item.href) ? "bg-indigo-500/15 text-indigo-600 dark:text-indigo-300" : "text-muted-foreground"
                }`}
              >
                <Icon className="h-4 w-4" />
                {item.label}
              </Link>
            );
          })}
        </div>
      )}

      {/* Main Content */}
      <main className="flex-1 lg:pl-64">
        <div className="container py-6 md:py-8 max-w-7xl">{children}</div>
      </main>
    </div>
  );
}
