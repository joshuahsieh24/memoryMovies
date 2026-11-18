"use client";

import { useState, useCallback, useRef } from "react";
import Image from "next/image";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Skeleton, PosterSkeleton } from "@/components/ui/skeleton";
import { Badge } from "@/components/ui/badge";
import { searchMovies, searchSemantic, saveFilm } from "@/lib/api";
import { formatYear, cn } from "@/lib/utils";
import type { FilmSearchResult } from "@/types";
import { Search, Plus, Check } from "lucide-react";

// "title" asks TMDb by name; "description" ranks the local index by meaning.
type SearchMode = "title" | "description";

interface FilmSearchProps {
  onSaved?: (film: FilmSearchResult) => void;
}

export function FilmSearch({ onSaved }: FilmSearchProps) {
  const [query, setQuery] = useState("");
  const [mode, setMode] = useState<SearchMode>("title");
  const [results, setResults] = useState<FilmSearchResult[]>([]);
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState<number | null>(null);
  const [saved, setSaved] = useState<Set<number>>(new Set());
  const debounceRef = useRef<ReturnType<typeof setTimeout>>();

  const runSearch = useCallback((value: string, searchMode: SearchMode) => {
    clearTimeout(debounceRef.current);
    if (!value.trim()) {
      setResults([]);
      return;
    }
    debounceRef.current = setTimeout(async () => {
      setLoading(true);
      try {
        const data =
          searchMode === "description"
            ? await searchSemantic(value.trim())
            : await searchMovies(value.trim());
        setResults(data);
      } catch {
        setResults([]);
      } finally {
        setLoading(false);
      }
    }, 380);
  }, []);

  const handleSearch = (value: string) => {
    setQuery(value);
    runSearch(value, mode);
  };

  const handleMode = (next: SearchMode) => {
    if (next === mode) return;
    setMode(next);
    setResults([]);
    runSearch(query, next);
  };

  const handleSave = async (film: FilmSearchResult) => {
    if (saving === film.tmdb_id || saved.has(film.tmdb_id) || film.is_saved) return;
    setSaving(film.tmdb_id);
    try {
      await saveFilm(film.tmdb_id);
      setSaved((prev) => new Set([...prev, film.tmdb_id]));
      onSaved?.(film);
    } catch {
      // silently fail — could show toast
    } finally {
      setSaving(null);
    }
  };

  const isSaved = (film: FilmSearchResult) =>
    film.is_saved || saved.has(film.tmdb_id);

  return (
    <div className="space-y-6">
      <div className="relative">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-faint" />
        <Input
          value={query}
          onChange={(e) => handleSearch(e.target.value)}
          placeholder={mode === "description" ? "Describe a film…" : "Search for a film…"}
          className="pl-9 h-11 text-base"
          autoFocus
        />
      </div>

      <div className="flex items-center gap-1 text-xs" role="group" aria-label="Search mode">
        {(["title", "description"] as const).map((m) => (
          <button
            key={m}
            type="button"
            onClick={() => handleMode(m)}
            aria-pressed={mode === m}
            className={cn(
              "px-2.5 py-1 rounded-full transition-colors",
              mode === m ? "bg-ink text-paper" : "text-muted hover:text-ink"
            )}
          >
            {m === "title" ? "By title" : "By description"}
          </button>
        ))}
      </div>

      {loading && (
        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-4">
          {Array.from({ length: 10 }).map((_, i) => (
            <div key={i} className="space-y-2.5">
              <PosterSkeleton />
              <Skeleton className="h-3.5 w-3/4" />
              <Skeleton className="h-3 w-1/2" />
            </div>
          ))}
        </div>
      )}

      {!loading && results.length > 0 && (
        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-x-4 gap-y-8 animate-fade-in">
          {results.map((film) => (
            <SearchResultCard
              key={film.tmdb_id}
              film={film}
              onSave={() => handleSave(film)}
              isSaved={isSaved(film)}
              isSaving={saving === film.tmdb_id}
            />
          ))}
        </div>
      )}

      {!loading && query && results.length === 0 && (
        <div className="py-16 text-center">
          <p className="text-muted text-sm">No results for "{query}"</p>
        </div>
      )}

      {!query && (
        <div className="py-20 text-center">
          <p className="text-faint text-sm">Films, not reviews. Search for something that stayed.</p>
        </div>
      )}
    </div>
  );
}

function SearchResultCard({
  film,
  onSave,
  isSaved,
  isSaving,
}: {
  film: FilmSearchResult;
  onSave: () => void;
  isSaved: boolean;
  isSaving: boolean;
}) {
  const year = formatYear(film.release_date);

  return (
    <div className="group space-y-2.5">
      <div className="relative aspect-poster bg-inset rounded-md overflow-hidden shadow-poster">
        {film.poster_url ? (
          <Image
            src={film.poster_url}
            alt={film.title}
            fill
            sizes="(max-width: 640px) 42vw, 200px"
            className="object-cover"
          />
        ) : (
          <div className="absolute inset-0 flex items-center justify-center p-3">
            <span className="text-faint text-xs text-center leading-relaxed">{film.title}</span>
          </div>
        )}

        <button
          onClick={onSave}
          disabled={isSaved || isSaving}
          className={cn(
            "absolute bottom-2 right-2 w-8 h-8 rounded-full flex items-center justify-center transition-all",
            isSaved
              ? "bg-ink text-paper cursor-default"
              : "bg-paper/90 text-ink hover:bg-ink hover:text-paper opacity-0 group-hover:opacity-100",
            isSaving && "opacity-60 cursor-wait"
          )}
          aria-label={isSaved ? "Saved" : "Add to archive"}
        >
          {isSaved ? <Check className="w-3.5 h-3.5" /> : <Plus className="w-3.5 h-3.5" />}
        </button>
      </div>

      <div className="space-y-0.5">
        <p className="text-sm font-medium text-ink leading-snug">{film.title}</p>
        <p className="text-xs text-faint">
          {[year, film.director].filter(Boolean).join(" · ")}
        </p>
        {film.genres && film.genres.length > 0 && (
          <div className="flex flex-wrap gap-1 pt-0.5">
            {film.genres.slice(0, 2).map((g) => (
              <Badge key={g} variant="muted">{g}</Badge>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
