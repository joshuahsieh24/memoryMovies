"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import Image from "next/image";
import { getFilm, getFilmEntries } from "@/lib/api";
import { FilmPoster } from "@/components/film/FilmPoster";
import { DiaryEntryCard } from "@/components/diary/DiaryEntryCard";
import { DiaryEntryForm } from "@/components/diary/DiaryEntryForm";
import { Button } from "@/components/ui/button";
import { Skeleton, PosterSkeleton } from "@/components/ui/skeleton";
import { formatRuntime } from "@/lib/utils";
import type { Film, DiaryEntry } from "@/types";
import { ArrowLeft, Plus } from "lucide-react";

export default function FilmPage() {
  const { filmId } = useParams<{ filmId: string }>();
  const router = useRouter();

  const [film, setFilm] = useState<Film | null>(null);
  const [entries, setEntries] = useState<DiaryEntry[]>([]);
  const [loading, setLoading] = useState(true);
  const [addingEntry, setAddingEntry] = useState(false);

  useEffect(() => {
    Promise.all([getFilm(filmId), getFilmEntries(filmId)])
      .then(([f, e]) => {
        setFilm(f);
        setEntries(e);
      })
      .finally(() => setLoading(false));
  }, [filmId]);

  if (loading) return <FilmPageSkeleton />;
  if (!film) return (
    <div className="max-w-2xl mx-auto px-6 py-16 text-center">
      <p className="text-muted text-sm">Film not found.</p>
    </div>
  );

  const year = film.release_date?.slice(0, 4);
  const backdropUrl = film.backdrop_path
    ? `https://image.tmdb.org/t/p/w1280${film.backdrop_path}`
    : null;

  return (
    <div className="max-w-2xl mx-auto px-6 pb-24">
      {/* Backdrop — ambient, not dominant */}
      {backdropUrl && (
        <div className="relative -mx-6 h-36 mb-0 overflow-hidden">
          <Image
            src={backdropUrl}
            alt=""
            fill
            className="object-cover object-center opacity-40"
            priority
          />
          <div className="absolute inset-0 bg-gradient-to-b from-paper/20 to-paper" />
        </div>
      )}

      {/* Back */}
      <div className={backdropUrl ? "-mt-6 mb-8 relative z-10" : "pt-12 mb-8"}>
        <button
          onClick={() => router.back()}
          className="flex items-center gap-1.5 text-xs text-faint hover:text-muted transition-colors"
        >
          <ArrowLeft className="w-3.5 h-3.5" />
          Back
        </button>
      </div>

      {/* Film header */}
      <div className="flex gap-6 mb-10">
        <div className="shrink-0 w-28 sm:w-32">
          <FilmPoster
            src={film.poster_url}
            alt={film.title}
            className="shadow-poster"
            priority
          />
        </div>

        <div className="flex-1 min-w-0 pt-1 space-y-3">
          <div>
            <h1 className="text-xl font-medium text-ink tracking-tight leading-tight">
              {film.title}
            </h1>
            {film.original_title && film.original_title !== film.title && (
              <p className="text-sm text-faint mt-0.5 italic">{film.original_title}</p>
            )}
          </div>

          <div className="flex flex-wrap items-center gap-x-2.5 gap-y-1 text-xs text-muted">
            {year && <span>{year}</span>}
            {film.director && (
              <>
                <span className="text-border">·</span>
                <span>{film.director}</span>
              </>
            )}
            {film.runtime && (
              <>
                <span className="text-border">·</span>
                <span>{formatRuntime(film.runtime)}</span>
              </>
            )}
          </div>

          {film.overview && (
            <p className="text-sm text-muted leading-relaxed">
              {film.overview.slice(0, 240)}{film.overview.length > 240 ? "…" : ""}
            </p>
          )}

          {film.cast_summary && (
            <p className="text-xs text-faint">{film.cast_summary}</p>
          )}
        </div>
      </div>

      {/* Divider */}
      <div className="border-t border-border mb-8" />

      {/* Entries */}
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <p className="text-xs text-faint">
            {entries.length === 0
              ? "No entries yet"
              : entries.length === 1
              ? "1 entry"
              : `${entries.length} entries`}
          </p>
          {!addingEntry && (
            <Button
              variant="ghost"
              size="sm"
              onClick={() => setAddingEntry(true)}
              className="text-xs"
            >
              <Plus className="w-3.5 h-3.5" />
              Add entry
            </Button>
          )}
        </div>

        {addingEntry && (
          <div className="border border-border rounded-xl p-5 bg-white animate-fade-in">
            <DiaryEntryForm
              filmId={film.id}
              filmTitle={film.title}
              onSaved={(entry) => {
                setEntries((prev) => [entry, ...prev]);
                setAddingEntry(false);
              }}
              onCancel={() => setAddingEntry(false)}
            />
          </div>
        )}

        {entries.length > 0 && (
          <div className="space-y-0">
            {entries.map((entry) => (
              <DiaryEntryCard
                key={entry.id}
                entry={entry}
                filmTitle={film.title}
                onUpdated={(updated) =>
                  setEntries((prev) => prev.map((e) => (e.id === updated.id ? updated : e)))
                }
                onDeleted={(id) =>
                  setEntries((prev) => prev.filter((e) => e.id !== id))
                }
              />
            ))}
          </div>
        )}

        {entries.length === 0 && !addingEntry && (
          <div className="py-12">
            <p className="text-xs text-faint">Nothing written here yet.</p>
          </div>
        )}
      </div>
    </div>
  );
}

function FilmPageSkeleton() {
  return (
    <div className="max-w-2xl mx-auto px-6 pt-12 pb-24">
      <div className="flex gap-6 mb-10">
        <PosterSkeleton className="w-28 sm:w-32 shrink-0" />
        <div className="flex-1 space-y-3 pt-1">
          <Skeleton className="h-6 w-56" />
          <Skeleton className="h-3.5 w-40" />
          <Skeleton className="h-3.5 w-full" />
          <Skeleton className="h-3.5 w-3/4" />
        </div>
      </div>
    </div>
  );
}
