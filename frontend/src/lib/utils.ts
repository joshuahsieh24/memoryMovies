import { type ClassValue, clsx } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatYear(dateStr?: string): string {
  if (!dateStr) return "";
  return dateStr.slice(0, 4);
}

export function formatWatchedDate(dateStr: string): string {
  try {
    const d = new Date(dateStr + "T00:00:00");
    return d.toLocaleDateString("en-US", { month: "long", day: "numeric", year: "numeric" });
  } catch {
    return dateStr;
  }
}

export function formatRuntime(minutes?: number): string {
  if (!minutes) return "";
  const h = Math.floor(minutes / 60);
  const m = minutes % 60;
  if (h === 0) return `${m}m`;
  if (m === 0) return `${h}h`;
  return `${h}h ${m}m`;
}

export function excerpt(text: string | undefined, length = 140): string {
  if (!text) return "";
  if (text.length <= length) return text;
  return text.slice(0, length).trimEnd() + "…";
}

export function themeLabel(name: string): string {
  return name.charAt(0).toUpperCase() + name.slice(1);
}

export function scoreToWidth(score: number): string {
  const pct = Math.round(Math.max(0, Math.min(1, score / 0.6)) * 100);
  return `${pct}%`;
}
