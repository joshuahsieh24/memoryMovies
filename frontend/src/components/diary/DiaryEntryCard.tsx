"use client";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { formatWatchedDate, excerpt } from "@/lib/utils";
import type { DiaryEntry } from "@/types";
import { Pencil, Trash2 } from "lucide-react";
import { useState } from "react";
import { DiaryEntryForm } from "./DiaryEntryForm";
import { deleteEntry } from "@/lib/api";

interface DiaryEntryCardProps {
  entry: DiaryEntry;
  filmTitle: string;
  onUpdated?: (entry: DiaryEntry) => void;
  onDeleted?: (id: string) => void;
  compact?: boolean;
}

export function DiaryEntryCard({
  entry,
  filmTitle,
  onUpdated,
  onDeleted,
  compact = false,
}: DiaryEntryCardProps) {
  const [editing, setEditing] = useState(false);
  const [deleting, setDeleting] = useState(false);

  const handleDelete = async () => {
    if (!confirm("Remove this entry?")) return;
    setDeleting(true);
    try {
      await deleteEntry(entry.id);
      onDeleted?.(entry.id);
    } finally {
      setDeleting(false);
    }
  };

  if (editing) {
    return (
      <div className="border border-border rounded-xl p-5 bg-white">
        <DiaryEntryForm
          filmId={entry.film_id}
          filmTitle={filmTitle}
          existingEntry={entry}
          onSaved={(updated) => {
            setEditing(false);
            onUpdated?.(updated);
          }}
          onCancel={() => setEditing(false)}
        />
      </div>
    );
  }

  return (
    <div className="group border-t border-border pt-5 first:border-t-0 first:pt-0">
      <div className="flex items-start justify-between gap-4">
        <div className="space-y-3 flex-1 min-w-0">
          {/* Date + rewatch badge */}
          <div className="flex items-center gap-2.5 flex-wrap">
            <span className="text-xs font-medium text-muted">
              {formatWatchedDate(entry.watched_on)}
            </span>
            {entry.rewatch_number > 1 && (
              <Badge variant="muted">Rewatch #{entry.rewatch_number}</Badge>
            )}
            {entry.life_chapter && (
              <Badge variant="accent">{entry.life_chapter.name}</Badge>
            )}
            {entry.rating !== null && entry.rating !== undefined && (
              <span className="text-xs text-faint tabular-nums">{entry.rating}/10</span>
            )}
          </div>

          {/* Short note */}
          {entry.short_note && (
            <p className="text-sm text-ink leading-relaxed">
              {compact ? excerpt(entry.short_note, 200) : entry.short_note}
            </p>
          )}

          {/* What stayed */}
          {entry.what_stayed_with_you && (
            <div className="space-y-1">
              <p className="label">What stayed</p>
              <p className="text-sm text-muted leading-relaxed italic">
                {compact ? excerpt(entry.what_stayed_with_you, 160) : entry.what_stayed_with_you}
              </p>
            </div>
          )}

          {/* Why now */}
          {entry.why_now && !compact && (
            <div className="space-y-1">
              <p className="label">Why now</p>
              <p className="text-sm text-muted leading-relaxed">{entry.why_now}</p>
            </div>
          )}

          {/* Full reflection — only on non-compact */}
          {entry.reflection_text && !compact && (
            <div className="space-y-1">
              <p className="label">Reflection</p>
              <p className="text-sm text-muted leading-relaxed whitespace-pre-wrap">
                {entry.reflection_text}
              </p>
            </div>
          )}

          {/* Tags */}
          {entry.tags.length > 0 && (
            <div className="flex flex-wrap gap-1.5">
              {entry.tags.map((tag) => (
                <Badge key={tag.id}>{tag.name}</Badge>
              ))}
            </div>
          )}

          {/* Watched with */}
          {entry.watched_with && !compact && (
            <p className="text-xs text-faint">With {entry.watched_with}</p>
          )}
        </div>

        {/* Actions */}
        <div className="flex items-center gap-1 opacity-0 group-hover:opacity-100 transition-opacity shrink-0">
          <Button
            variant="ghost"
            size="icon"
            onClick={() => setEditing(true)}
            aria-label="Edit entry"
          >
            <Pencil className="w-3.5 h-3.5" />
          </Button>
          <Button
            variant="ghost"
            size="icon"
            onClick={handleDelete}
            disabled={deleting}
            aria-label="Delete entry"
            className="text-red-400 hover:text-red-600 hover:bg-red-50"
          >
            <Trash2 className="w-3.5 h-3.5" />
          </Button>
        </div>
      </div>
    </div>
  );
}
