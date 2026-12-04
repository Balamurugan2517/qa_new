"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { toast } from "sonner";
import { FolderPlus, Globe, Play, Trash2, AlertCircle, Layers } from "lucide-react";

import { DashboardLayout } from "@/components/dashboard-layout";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { api, ProjectItem } from "@/lib/api";

const ENV_BADGE: Record<string, string> = {
  production: "bg-emerald-500/15 text-emerald-700 dark:text-emerald-300 border-emerald-500/30",
  staging: "bg-amber-500/15 text-amber-700 dark:text-amber-300 border-amber-500/30",
  development: "bg-sky-500/15 text-sky-700 dark:text-sky-300 border-sky-500/30",
};

export default function ProjectsPage() {
  const router = useRouter();
  const [projects, setProjects] = useState<ProjectItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [showCreate, setShowCreate] = useState(false);
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [baseUrl, setBaseUrl] = useState("https://example.com");
  const [env, setEnv] = useState("production");
  const [saving, setSaving] = useState(false);

  const loadProjects = async () => {
    try {
      const data = await api.getProjects();
      setProjects(data);
    } catch (err) {
      toast.error("Failed to load projects");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadProjects();
  }, []);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!name.trim()) return;
    setSaving(true);
    try {
      await api.createProject({
        name: name.trim(),
        description: description.trim() || undefined,
        default_environment: env,
        base_url: baseUrl.trim() || undefined,
      });
      toast.success("Project created!");
      setName("");
      setDescription("");
      setShowCreate(false);
      await loadProjects();
    } catch (err) {
      toast.error(err instanceof Error ? err.message : "Failed to create project");
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async (id: number) => {
    try {
      await api.deleteProject(id);
      toast.success("Project deleted");
      await loadProjects();
    } catch (err) {
      toast.error("Failed to delete project");
    }
  };

  const handleRunScan = async (project: ProjectItem) => {
    const site = project.websites?.[0];
    if (!site) {
      toast.error("No website registered for this project.");
      return;
    }
    try {
      const run = await api.createRun({
        website_id: site.id,
        project_id: project.id,
        target_url: site.base_url,
        authorized: true,
      });
      toast.success(`Scan launched for ${site.base_url}`);
      router.push(`/runs?id=${run.id}`);
    } catch (err) {
      toast.error(err instanceof Error ? err.message : "Failed to launch scan");
    }
  };

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl md:text-3xl font-extrabold tracking-tight flex items-center gap-2">
              <Layers className="h-7 w-7 text-sky-500" />
              Projects & Target Websites
            </h1>
            <p className="text-sm text-muted-foreground mt-1">
              Organize websites by environment, domain scope, and audit history.
            </p>
          </div>
          <Button
            onClick={() => setShowCreate(!showCreate)}
            className="bg-gradient-to-r from-sky-500 to-indigo-600 text-white shadow-md shadow-sky-500/20"
          >
            <FolderPlus className="mr-2 h-4 w-4" />
            New Project
          </Button>
        </div>

        {showCreate && (
          <Card className="border-indigo-500/30 shadow-lg">
            <CardHeader>
              <CardTitle className="text-base">Register New Project & Website</CardTitle>
              <CardDescription>Define target URL and environment scope</CardDescription>
            </CardHeader>
            <CardContent>
              <form onSubmit={handleCreate} className="grid gap-4 sm:grid-cols-2">
                <div>
                  <label htmlFor="proj-name" className="text-xs font-semibold block mb-1">
                    Project Name *
                  </label>
                  <Input
                    id="proj-name"
                    required
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    placeholder="Corporate Marketing Site"
                  />
                </div>
                <div>
                  <label htmlFor="proj-url" className="text-xs font-semibold block mb-1">
                    Primary Website URL *
                  </label>
                  <Input
                    id="proj-url"
                    type="url"
                    required
                    value={baseUrl}
                    onChange={(e) => setBaseUrl(e.target.value)}
                    placeholder="https://example.com"
                  />
                </div>
                <div>
                  <label htmlFor="proj-desc" className="text-xs font-semibold block mb-1">
                    Description
                  </label>
                  <Input
                    id="proj-desc"
                    value={description}
                    onChange={(e) => setDescription(e.target.value)}
                    placeholder="Public-facing portal & landing pages"
                  />
                </div>
                <div>
                  <label htmlFor="proj-env" className="text-xs font-semibold block mb-1">
                    Environment
                  </label>
                  <select
                    id="proj-env"
                    value={env}
                    onChange={(e) => setEnv(e.target.value)}
                    className="w-full h-10 rounded-md border bg-background px-3 text-sm"
                  >
                    <option value="production">Production</option>
                    <option value="staging">Staging</option>
                    <option value="development">Development</option>
                  </select>
                </div>
                <div className="sm:col-span-2 flex justify-end gap-2">
                  <Button type="button" variant="outline" onClick={() => setShowCreate(false)}>
                    Cancel
                  </Button>
                  <Button type="submit" disabled={saving}>
                    {saving ? "Creating..." : "Create Project"}
                  </Button>
                </div>
              </form>
            </CardContent>
          </Card>
        )}

        {loading ? (
          <div className="text-center py-12 text-muted-foreground">Loading projects...</div>
        ) : (
          <div className="grid gap-5 md:grid-cols-2 lg:grid-cols-3">
            {projects.map((p) => (
              <Card
                key={p.id}
                className="flex flex-col justify-between border-t-4 border-t-indigo-500 hover:shadow-lg transition-all"
              >
                <CardHeader>
                  <div className="flex items-start justify-between gap-2">
                    <CardTitle className="text-lg flex items-center gap-2">
                      <Globe className="h-4 w-4 text-sky-500 shrink-0" />
                      <span className="truncate">{p.name}</span>
                    </CardTitle>
                    <span
                      className={`text-[11px] font-semibold px-2 py-0.5 rounded-full border capitalize ${
                        ENV_BADGE[p.default_environment] || ENV_BADGE.production
                      }`}
                    >
                      {p.default_environment}
                    </span>
                  </div>
                  <CardDescription className="line-clamp-2">
                    {p.description || "No description provided"}
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="rounded-lg bg-muted/60 p-2.5 text-xs space-y-1">
                    {p.websites?.length ? (
                      p.websites.map((w) => (
                        <div key={w.id} className="font-mono text-indigo-600 dark:text-indigo-300 truncate">
                          {w.base_url}
                        </div>
                      ))
                    ) : (
                      <div className="text-muted-foreground">No websites linked</div>
                    )}
                  </div>

                  <div className="flex items-center justify-between text-xs">
                    <span className="text-muted-foreground font-medium">{p.runs_count} test runs</span>
                    <span className="flex items-center gap-1 font-semibold text-rose-600 dark:text-rose-400">
                      <AlertCircle className="h-3.5 w-3.5" />
                      {p.open_issues} open issues
                    </span>
                  </div>

                  <div className="flex gap-2 pt-1">
                    <Button
                      size="sm"
                      onClick={() => handleRunScan(p)}
                      className="flex-1 bg-gradient-to-r from-indigo-600 to-violet-600 text-white"
                    >
                      <Play className="mr-1.5 h-3.5 w-3.5" />
                      Run Audit
                    </Button>
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() => handleDelete(p.id)}
                      aria-label={`Delete ${p.name}`}
                      className="text-rose-600 hover:bg-rose-500/10"
                    >
                      <Trash2 className="h-3.5 w-3.5" />
                    </Button>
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
