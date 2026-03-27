"use client";

import Link from "next/link";
import { useMemoryLane } from "@/lib/hooks";
import { MemoryModule } from "@/components/memory/MemoryModule";
import { Skeleton } from "@/components/ui/skeleton";
import { HelpCircle } from "lucide-react";

export default function MemoryLanePage() {
  const { data, loading, updating } = useMemoryLane();

  const hasContent = (data?.modules?.length ?? 0) > 0;

  return (
    <div className="max-w-2xl mx-auto px-6 py-12">

      {/* Header */}
      <div className="mb-10 flex items-end justify-between">
        <div>
          <h1 className="text-xl font-medium text-ink tracking-tight">Memory Lane</h1>
          <p className="mt-1 text-sm text-muted">
            Films from other chapters of your life.
          </p>
        </div>
        <Link
          href="/about"
          className="flex items-center gap-1.5 text-xs text-faint hover:text-muted transition-colors"
        >
          <HelpCircle className="w-3.5 h-3.5" />
          How this works
        </Link>
      </div>

      {/* Loading */}
      {loading && <MemorySkeleton />}

      {/* Empty + updating */}
      {!loading && !hasContent && updating && (
        <div className="py-24 space-y-3">
          <p className="text-sm text-muted">Folding your entries in…</p>
          <MemorySkeleton />
        </div>
      )}

      {/* Empty, not updating */}
      {!loading && !hasContent && !updating && (
        <div className="py-24 space-y-3">
          <p className="text-sm text-muted">Nothing to surface yet.</p>
          <p className="text-xs text-faint leading-relaxed max-w-sm">
            Add a few films with notes. Memory Lane surfaces things worth returning to —
            anniversaries, echoes, films almost forgotten.
          </p>
          <Link href="/archive" className="inline-block mt-2 text-xs text-muted hover:text-ink transition-colors underline underline-offset-2">
            Go to archive
          </Link>
        </div>
      )}

      {/* Content */}
      {!loading && hasContent && (
        <div className="space-y-14 animate-fade-in">
          {updating && (
            <p className="text-xs text-faint -mt-4">Folding your entries in…</p>
          )}
          {data!.modules.map((module) => (
            <MemoryModule key={module.key} module={module} />
          ))}

          {/* Footer */}
          {data?.generated_at && (
            <div className="pt-2 border-t border-border">
              <p className="text-xs text-faint">
                Last updated{" "}
                {new Date(data.generated_at).toLocaleDateString("en-US", {
                  month: "long",
                  day: "numeric",
                })}.
                {" "}
                <Link href="/about" className="hover:text-muted transition-colors underline underline-offset-2">
                  How this works
                </Link>
              </p>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

function MemorySkeleton() {
  return (
    <div className="space-y-14">
      {[1, 2].map((i) => (
        <div key={i} className="space-y-6">
          <Skeleton className="h-3 w-28" />
          <div className="space-y-8">
            {[1, 2].map((j) => (
              <div key={j} className="grid grid-cols-[72px_1fr] gap-5">
                <Skeleton className="w-[72px] aspect-poster rounded" />
                <div className="space-y-2 pt-0.5">
                  <Skeleton className="h-4 w-36" />
                  <Skeleton className="h-3 w-full" />
                  <Skeleton className="h-3 w-4/5" />
                  <Skeleton className="h-3 w-24 mt-1" />
                </div>
              </div>
            ))}
          </div>
        </div>
      ))}
    </div>
  );
}
