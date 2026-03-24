"use client";

import Link from "next/link";
import { useAnalysis } from "@/lib/hooks";
import { ThemeBlock } from "@/components/taste/ThemeBlock";
import { Skeleton } from "@/components/ui/skeleton";
import { themeLabel } from "@/lib/utils";

// Short interpretive phrase per theme — shown in the "You return to" grid
const THEME_PHRASE: Record<string, string> = {
  longing:              "wanting what cannot be reached",
  tenderness:           "softness and the need to be held",
  grief:                "the weight of what's gone",
  becoming:             "who someone is still turning into",
  "complexity of love": "love as difficulty, not rescue",
  ambition:             "the cost of wanting to be someone",
  memory:               "the past as shelter and as burden",
  beauty:               "the world as it actually is",
  faith:                "what holds when everything else falls",
  loneliness:           "the distance inside solitude",
  "quiet resilience":   "endurance without applause",
  home:                 "the pull toward where you came from",
};

export default function TastePage() {
  const { data, loading, updating } = useAnalysis();

  const hasThemes = (data?.recurring_themes.length ?? 0) > 0;
  const hasClusters = (data?.taste_clusters.length ?? 0) > 0;
  const entryCount = data?.entry_count ?? 0;
  const topThemes = data?.recurring_themes.slice(0, 4) ?? [];

  return (
    <div className="max-w-2xl mx-auto px-6 py-14">

      {/* Page header */}
      <div className="mb-12">
        <div className="flex items-start justify-between gap-4">
          <div>
            <p className="label mb-2.5">Still</p>
            <h1 className="text-2xl font-medium text-ink tracking-tight leading-tight">
              Taste
            </h1>
          </div>
          <Link
            href="/about"
            className="text-xs text-faint hover:text-muted transition-colors pt-1"
          >
            How this works
          </Link>
        </div>
        <p className="mt-3 text-sm text-muted max-w-xs leading-relaxed">
          Patterns that have started to recur in what you watch and write.
        </p>
      </div>

      {/* Loading */}
      {loading && <TasteSkeleton />}

      {/* No data, no update */}
      {!loading && !data && !updating && (
        <div className="py-20 space-y-3">
          <p className="text-sm text-muted">Still forming.</p>
          <p className="text-xs text-faint leading-relaxed max-w-sm">
            Add a few films and notes. Taste becomes clearer once there's
            something to find patterns in.
          </p>
        </div>
      )}

      {/* Updating, no data yet */}
      {updating && !data && (
        <div className="py-20 space-y-4">
          <p className="text-sm text-muted">Reading the archive…</p>
          <TasteSkeleton />
        </div>
      )}

      {/* Main content */}
      {data && (
        <div className="space-y-14 animate-fade-in">

          {updating && (
            <p className="text-xs text-faint -mt-6">Patterns updating…</p>
          )}

          {/* ── Personal read ── featured block */}
          {data.personal_read && (
            <section className="bg-surface rounded-2xl px-7 py-8">
              <p className="text-[16px] text-ink leading-[1.85] font-normal">
                {data.personal_read.summary}
              </p>
              <p className="mt-5 text-xs text-faint leading-relaxed">
                Based on {entryCount} {entryCount === 1 ? "entry" : "entries"}.
                {data.personal_read.confidence === "inferred" && (
                  <> Patterns sharpen with more reflections.</>
                )}
              </p>
            </section>
          )}

          {/* Not enough data */}
          {!data.personal_read && entryCount < 3 && (
            <section className="bg-surface rounded-2xl px-7 py-8">
              <p className="text-sm text-muted leading-relaxed">
                {entryCount === 0
                  ? "Nothing to read yet. Search for a film and add a note."
                  : "Taste is still forming. Add a few more reflections."}
              </p>
            </section>
          )}

          {/* ── You return to ── top-theme grid */}
          {topThemes.length >= 2 && (
            <section>
              <p className="label mb-6">You return to</p>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-x-8 gap-y-6">
                {topThemes.map((theme) => (
                  <div key={theme.name} className="space-y-1.5">
                    <p className="text-sm font-medium text-ink leading-snug">
                      {themeLabel(theme.name)}
                    </p>
                    <p className="text-xs text-muted leading-relaxed">
                      {THEME_PHRASE[theme.name] ?? theme.name}
                    </p>
                  </div>
                ))}
              </div>
            </section>
          )}

          {/* ── Recurring themes ── detailed with evidence */}
          {hasThemes && (
            <section>
              <p className="label mb-1">Evidence</p>
              <p className="text-xs text-faint mb-6 leading-relaxed">
                What the entries say, and which films carry it.
              </p>
              <div>
                {data.recurring_themes.map((theme) => (
                  <ThemeBlock key={theme.name} theme={theme} />
                ))}
              </div>
            </section>
          )}

          {/* ── Taste over time ── */}
          {data.taste_shift_summary && (
            <section className="space-y-2.5">
              <p className="label">Over time</p>
              <p className="text-sm text-muted leading-relaxed">
                {data.taste_shift_summary}
              </p>
            </section>
          )}

          {/* ── Films at the center ── */}
          {hasClusters && (
            <section>
              <p className="label mb-1">Films at the center</p>
              <p className="text-xs text-faint mb-6 leading-relaxed">
                Informal constellations, not genre categories.
              </p>
              <div className="space-y-0">
                {data.taste_clusters.map((cluster, i) => (
                  <div
                    key={i}
                    className="py-5 border-t border-border first:border-t-0 first:pt-0"
                  >
                    <div className="flex items-baseline justify-between gap-4">
                      <span className="text-sm font-medium text-ink">
                        {themeLabel(cluster.label)}
                      </span>
                      <span className="text-xs text-faint shrink-0 tabular-nums">
                        {cluster.entry_count}{" "}
                        {cluster.entry_count === 1 ? "film" : "films"}
                      </span>
                    </div>
                    {cluster.film_titles.length > 0 && (
                      <p className="mt-1.5 text-xs text-faint leading-relaxed">
                        {cluster.film_titles.slice(0, 5).join("  ·  ")}
                      </p>
                    )}
                    {cluster.description && (
                      <p className="mt-1.5 text-xs text-muted leading-relaxed">
                        {cluster.description}
                      </p>
                    )}
                  </div>
                ))}
              </div>
            </section>
          )}

          {/* ── Footer ── */}
          <div className="pt-2 border-t border-border">
            <p className="text-xs text-faint leading-relaxed">
              Based on {entryCount} {entryCount === 1 ? "entry" : "entries"}.
              {data.generated_at && (
                <>
                  {" "}Updated{" "}
                  {new Date(data.generated_at).toLocaleDateString("en-US", {
                    month: "long",
                    day: "numeric",
                  })}.
                </>
              )}
              {" "}
              <Link
                href="/about"
                className="hover:text-muted transition-colors underline underline-offset-2"
              >
                How this works
              </Link>
            </p>
          </div>

        </div>
      )}
    </div>
  );
}

function TasteSkeleton() {
  return (
    <div className="space-y-10">
      <div className="bg-surface rounded-2xl px-7 py-8 space-y-3">
        <Skeleton className="h-4 w-full" />
        <Skeleton className="h-4 w-5/6" />
        <Skeleton className="h-4 w-3/4" />
        <Skeleton className="h-3 w-32 mt-2" />
      </div>
      <div className="space-y-0">
        <Skeleton className="h-3 w-24 mb-6" />
        {[1, 2, 3].map((i) => (
          <div key={i} className="py-7 border-t border-border first:border-t-0">
            <div className="flex justify-between items-start">
              <Skeleton className="h-4 w-28" />
              <Skeleton className="h-3 w-32" />
            </div>
            <div className="mt-3.5 pl-4 border-l-2 border-border">
              <Skeleton className="h-3 w-full mb-1.5" />
              <Skeleton className="h-3 w-3/4" />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
