import type { Metadata } from "next";
import { FilmSearch } from "@/components/film/FilmSearch";

export const metadata: Metadata = { title: "Search" };

export default function SearchPage() {
  return (
    <div className="max-w-5xl mx-auto px-6 py-10">
      <div className="mb-10 space-y-1">
        <h1 className="text-xl font-medium text-ink tracking-tight">Search</h1>
        <p className="mt-1 text-sm text-muted">Find a film to add to your archive.</p>
      </div>
      <FilmSearch />
    </div>
  );
}
