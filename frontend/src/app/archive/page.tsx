"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { FilmCard } from "@/components/film/FilmCard";
import { PosterSkeleton, Skeleton } from "@/components/ui/skeleton";
import { listArchive } from "@/lib/api";
import type { Film } from "@/types";
import { cn } from "@/lib/utils";

type SortOption = "recently_watched" | "title";

export default function ArchivePage() {
  const [films, setFilms] = useState<Film[]>([]);
  const [loading, setLoading] = useState(true);
  const [sort, setSort] = useState<SortOption>("recently_watched");

  useEffect(() => {
    setLoading(true);
    listArchive(sort)
      .then(setFilms)
      .finally(() => setLoading(false));
  }, [sort]);

  return (
    <div className="max-w-5xl mx-auto px-6 py-12">
      {/* Header */}
      <div className="flex items-end justify-between mb-10">
        <div>
          <h1 className="text-xl font-medium text-ink tracking-tight">Archive</h1>
          {!loading && films.length > 0 && (
            <p className="mt-1 text-sm text-faint">{films.length} films</p>
          )}
        </div>

        {/* Sort — simple text buttons, no heavy select */}
        <div className="flex items-center gap-3">
          {(["recently_watched", "title"] as SortOption[]).map((option) => (
            <button
              key={option}
              onClick={() => setSort(option)}
              className={cn(
                "text-xs transition-colors",
                sort === option ? "text-ink" : "text-faint hover:text-muted"
              )}
            >
              {option === "recently_watched" ? "Recent" : "A–Z"}
            </button>
          ))}
        </div>
      </div>

      {/* Loading */}
      {loading && (
        <div className="grid grid-cols-3 sm:grid-cols-4 md:grid-cols-5 lg:grid-cols-6 gap-x-4 gap-y-8">
          {Array.from({ length: 18 }).map((_, i) => (
            <div key={i} className="space-y-2.5">
              <PosterSkeleton />
              <Skeleton className="h-3 w-3/4" />
              <Skeleton className="h-3 w-1/2" />
            </div>
          ))}
        </div>
      )}

      {/* Empty */}
      {!loading && films.length === 0 && (
        <div className="py-32 space-y-3">
          <p className="text-sm text-muted">Your archive is quiet.</p>
          <p className="text-xs text-faint leading-relaxed max-w-sm">
            Search for a film to begin. Each one you save becomes part of the archive.
          </p>
          <Link
            href="/search"
            className="inline-block mt-2 text-xs text-muted hover:text-ink transition-colors underline underline-offset-2"
          >
            Search for a film
          </Link>
        </div>
      )}

      {/* Grid */}
      {!loading && films.length > 0 && (
        <div className="grid grid-cols-3 sm:grid-cols-4 md:grid-cols-5 lg:grid-cols-6 gap-x-4 gap-y-8 animate-fade-in">
          {films.map((film) => (
            <FilmCard key={film.id} film={film} />
          ))}
        </div>
      )}
    </div>
  );
}
