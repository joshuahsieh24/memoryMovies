import Image from "next/image";
import { excerpt } from "@/lib/utils";
import type { MemoryLaneModule, ResurfacedMemory } from "@/types";

interface MemoryModuleProps {
  module: MemoryLaneModule;
}

export function MemoryModule({ module }: MemoryModuleProps) {
  if (module.memories.length === 0) return null;

  const [first, ...rest] = module.memories;

  return (
    <section>
      {/* Module label */}
      <div className="mb-8">
        <p className="label">{module.title}</p>
        {module.subtitle && (
          <p className="mt-1.5 text-xs text-faint leading-relaxed">{module.subtitle}</p>
        )}
      </div>

      {/* Featured first card */}
      <FeaturedMemoryCard memory={first} />

      {/* Remaining cards */}
      {rest.length > 0 && (
        <div className="mt-8 space-y-7 border-t border-border pt-8">
          {rest.map((memory) => (
            <MemoryCard key={memory.id} memory={memory} />
          ))}
        </div>
      )}
    </section>
  );
}

function FeaturedMemoryCard({ memory }: { memory: ResurfacedMemory }) {
  const displayText = memory.entry_excerpt || memory.display_text;

  return (
    <div className="grid grid-cols-[88px_1fr] gap-6">
      {/* Larger poster for featured card */}
      <div className="shrink-0 w-[88px] aspect-poster bg-inset rounded overflow-hidden shadow-poster self-start">
        {memory.film_poster_url ? (
          <div className="relative w-full h-full">
            <Image
              src={memory.film_poster_url}
              alt={memory.film_title ?? ""}
              fill
              sizes="88px"
              className="object-cover"
            />
          </div>
        ) : (
          <div className="w-full h-full bg-surface" />
        )}
      </div>

      <div className="min-w-0 space-y-3 pt-0.5">
        {/* Title + year */}
        <div>
          {memory.film_title && (
            <p className="text-[15px] font-medium text-ink leading-snug">
              {memory.film_title}
            </p>
          )}
          {memory.film_year && (
            <p className="text-xs text-faint mt-0.5">{memory.film_year}</p>
          )}
        </div>

        {/* Excerpt — left-border quote */}
        {displayText && (
          <div className="pl-4 border-l-2 border-border">
            <p className="text-sm text-muted leading-[1.75] italic">
              {excerpt(displayText, 240)}
            </p>
          </div>
        )}

        {/* Date + context */}
        <div className="flex items-center gap-3">
          {memory.watched_on && (
            <p className="text-xs text-faint">
              {new Date(memory.watched_on + "T00:00:00").toLocaleDateString("en-US", {
                month: "long",
                year: "numeric",
              })}
            </p>
          )}
          {memory.context_label && (
            <p className="text-xs text-faint opacity-60">{memory.context_label}</p>
          )}
        </div>
      </div>
    </div>
  );
}

function MemoryCard({ memory }: { memory: ResurfacedMemory }) {
  const displayText = memory.entry_excerpt || memory.display_text;

  return (
    <div className="grid grid-cols-[64px_1fr] gap-5">
      {/* Slightly smaller poster for secondary cards */}
      <div className="shrink-0 w-[64px] aspect-poster bg-inset rounded overflow-hidden shadow-poster self-start">
        {memory.film_poster_url ? (
          <div className="relative w-full h-full">
            <Image
              src={memory.film_poster_url}
              alt={memory.film_title ?? ""}
              fill
              sizes="64px"
              className="object-cover"
            />
          </div>
        ) : (
          <div className="w-full h-full bg-surface" />
        )}
      </div>

      <div className="min-w-0 space-y-2 pt-0.5">
        <div className="flex items-baseline gap-2 flex-wrap">
          {memory.film_title && (
            <span className="text-sm font-medium text-ink leading-snug">
              {memory.film_title}
            </span>
          )}
          {memory.film_year && (
            <span className="text-xs text-faint">{memory.film_year}</span>
          )}
        </div>

        {displayText && (
          <p className="text-sm text-muted leading-[1.7] italic">
            "{excerpt(displayText, 180)}"
          </p>
        )}

        <div className="flex items-center gap-3 pt-0.5">
          {memory.watched_on && (
            <p className="text-xs text-faint">
              {new Date(memory.watched_on + "T00:00:00").toLocaleDateString("en-US", {
                month: "long",
                year: "numeric",
              })}
            </p>
          )}
          {memory.context_label && (
            <p className="text-xs text-faint opacity-60">{memory.context_label}</p>
          )}
        </div>
      </div>
    </div>
  );
}
