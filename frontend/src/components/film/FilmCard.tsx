"use client";

import Link from "next/link";
import { FilmPoster } from "./FilmPoster";
import { cn, formatYear } from "@/lib/utils";
import type { Film } from "@/types";

interface FilmCardProps {
  film: Film;
  className?: string;
  href?: string;
}

export function FilmCard({ film, className, href }: FilmCardProps) {
  const url = href ?? `/film/${film.id}`;
  const year = formatYear(film.release_date);

  return (
    <Link
      href={url}
      className={cn(
        "group block",
        className
      )}
    >
      <FilmPoster
        src={film.poster_url}
        alt={film.title}
        className="shadow-poster group-hover:shadow-card-hover transition-shadow duration-200"
        sizes="(max-width: 640px) 42vw, (max-width: 1024px) 25vw, 180px"
      />
      <div className="mt-2.5 space-y-0.5">
        <p className="text-sm font-medium text-ink leading-snug group-hover:text-accent transition-colors">
          {film.title}
        </p>
        <p className="text-xs text-faint">
          {[year, film.director].filter(Boolean).join(" · ")}
        </p>
        {film.entry_count > 0 && (
          <p className="text-2xs text-faint/70">
            {film.entry_count === 1 ? "1 entry" : `${film.entry_count} entries`}
          </p>
        )}
      </div>
    </Link>
  );
}
