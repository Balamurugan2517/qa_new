import { type ClassValue, clsx } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatDate(date: Date): string {
  return date.toLocaleDateString("en-US", {
    month: "short",
    day: "numeric",
    year: "numeric",
  });
}

export function formatNumber(num: number): string {
  return num.toLocaleString("en-US");
}

export function getStatusColor(status: string): string {
  switch (status.toLowerCase()) {
    case "passed":
      return "text-green-600";
    case "failed":
      return "text-red-600";
    case "blocked":
      return "text-amber-600";
    case "skipped":
      return "text-muted-foreground";
    default:
      return "text-muted-foreground";
  }
}

export function getSeverityColor(severity: string): string {
  switch (severity.toLowerCase()) {
    case "critical":
      return "text-red-600 bg-red-50 border-red-200";
    case "high":
      return "text-amber-600 bg-amber-50 border-amber-200";
    case "medium":
      return "text-blue-600 bg-blue-50 border-blue-200";
    case "low":
      return "text-green-600 bg-green-50 border-green-200";
    default:
      return "text-muted-foreground bg-muted border-border";
  }
}
