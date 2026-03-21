"use client";

import { useState } from "react";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Button } from "@/components/ui/button";
import { createEntry, updateEntry } from "@/lib/api";
import { cn } from "@/lib/utils";
import type { DiaryEntry, DiaryEntryCreate } from "@/types";
import { ChevronDown } from "lucide-react";

interface DiaryEntryFormProps {
  filmId: string;
  filmTitle: string;
  existingEntry?: DiaryEntry;
  onSaved?: (entry: DiaryEntry) => void;
  onCancel?: () => void;
}

export function DiaryEntryForm({
  filmId,
  filmTitle,
  existingEntry,
  onSaved,
  onCancel,
}: DiaryEntryFormProps) {
  const [form, setForm] = useState<Partial<DiaryEntryCreate>>({
    film_id: filmId,
    watched_on: existingEntry?.watched_on ?? new Date().toISOString().slice(0, 10),
    short_note: existingEntry?.short_note ?? "",
    what_stayed_with_you: existingEntry?.what_stayed_with_you ?? "",
    why_now: existingEntry?.why_now ?? "",
    reflection_text: existingEntry?.reflection_text ?? "",
    watched_with: existingEntry?.watched_with ?? "",
    rating: existingEntry?.rating ?? undefined,
    rewatch_number: existingEntry?.rewatch_number ?? 1,
    tag_names: existingEntry?.tags.map((t) => t.name) ?? [],
  });

  const [tagInput, setTagInput] = useState(form.tag_names?.join(", ") ?? "");
  const [expanded, setExpanded] = useState(false);
  const [saving, setSaving] = useState(false);

  const set = (key: keyof DiaryEntryCreate, value: unknown) =>
    setForm((prev) => ({ ...prev, [key]: value }));

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    const tags = tagInput
      .split(",")
      .map((t) => t.trim().toLowerCase())
      .filter(Boolean);

    const payload: DiaryEntryCreate = {
      film_id: filmId,
      watched_on: form.watched_on!,
      short_note: form.short_note || undefined,
      what_stayed_with_you: form.what_stayed_with_you || undefined,
      why_now: form.why_now || undefined,
      reflection_text: form.reflection_text || undefined,
      watched_with: form.watched_with || undefined,
      rating: form.rating ?? undefined,
      rewatch_number: form.rewatch_number ?? 1,
      tag_names: tags,
    };

    try {
      let entry: DiaryEntry;
      if (existingEntry) {
        entry = await updateEntry(existingEntry.id, payload);
      } else {
        entry = await createEntry(payload);
      }
      onSaved?.(entry);
    } catch {
      // could add error toast
    } finally {
      setSaving(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-5">
      <div className="flex items-start justify-between">
        <div>
          <p className="text-xs text-faint label mb-1">Recording an entry for</p>
          <p className="text-base font-medium text-ink">{filmTitle}</p>
        </div>
        {existingEntry && existingEntry.rewatch_number > 1 && (
          <span className="text-xs text-faint mt-1">Rewatch #{existingEntry.rewatch_number}</span>
        )}
      </div>

      <div className="divider" />

      {/* Required */}
      <Field label="When did you watch it?">
        <Input
          type="date"
          value={form.watched_on}
          onChange={(e) => set("watched_on", e.target.value)}
          required
        />
      </Field>

      <Field label="A note" hint="A sentence is enough.">
        <Textarea
          rows={2}
          placeholder="Something brief, or nothing at all."
          value={form.short_note}
          onChange={(e) => set("short_note", e.target.value)}
        />
      </Field>

      {/* Signature fields */}
      <div className="space-y-4 bg-surface/60 rounded-lg p-4">
        <Field label="What stayed with you?" hint="Optional. The thing that lingered.">
          <Textarea
            rows={2}
            placeholder="A scene, a feeling, a question."
            value={form.what_stayed_with_you}
            onChange={(e) => set("what_stayed_with_you", e.target.value)}
          />
        </Field>

        <Field label="Why now?" hint="Optional. Why this film at this moment in life.">
          <Textarea
            rows={2}
            placeholder="If it means something."
            value={form.why_now}
            onChange={(e) => set("why_now", e.target.value)}
          />
        </Field>
      </div>

      {/* Tags */}
      <Field label="Tags" hint="Comma-separated.">
        <Input
          placeholder="quiet, grief, revisited"
          value={tagInput}
          onChange={(e) => setTagInput(e.target.value)}
        />
      </Field>

      {/* Expandable details */}
      <button
        type="button"
        onClick={() => setExpanded(!expanded)}
        className="flex items-center gap-1.5 text-xs text-faint hover:text-muted transition-colors"
      >
        <ChevronDown className={cn("w-3.5 h-3.5 transition-transform", expanded && "rotate-180")} />
        {expanded ? "Less" : "More"} — reflection, rating, who you watched with
      </button>

      {expanded && (
        <div className="space-y-4 animate-fade-in">
          <Field label="Full reflection" hint="Optional. Private. Takes its time.">
            <Textarea
              rows={5}
              placeholder="Write as much or as little as you want."
              value={form.reflection_text}
              onChange={(e) => set("reflection_text", e.target.value)}
            />
          </Field>

          <div className="grid grid-cols-2 gap-4">
            <Field label="Rating" hint="0–10, optional.">
              <Input
                type="number"
                min={0}
                max={10}
                step={0.5}
                placeholder="—"
                value={form.rating ?? ""}
                onChange={(e) => set("rating", e.target.value ? parseFloat(e.target.value) : undefined)}
              />
            </Field>
            <Field label="Watched with">
              <Input
                placeholder="Name or description"
                value={form.watched_with}
                onChange={(e) => set("watched_with", e.target.value)}
              />
            </Field>
          </div>

          {existingEntry && (
            <Field label="Rewatch number">
              <Input
                type="number"
                min={1}
                value={form.rewatch_number}
                onChange={(e) => set("rewatch_number", parseInt(e.target.value))}
              />
            </Field>
          )}
        </div>
      )}

      <div className="divider" />

      <div className="flex items-center gap-3">
        <Button type="submit" disabled={saving} size="md">
          {saving ? "Saving…" : existingEntry ? "Update" : "Save entry"}
        </Button>
        {onCancel && (
          <Button type="button" variant="ghost" size="md" onClick={onCancel}>
            Cancel
          </Button>
        )}
      </div>
    </form>
  );
}

function Field({
  label,
  hint,
  children,
}: {
  label: string;
  hint?: string;
  children: React.ReactNode;
}) {
  return (
    <div className="space-y-1.5">
      <div className="flex items-baseline gap-2">
        <label className="text-xs font-medium text-muted">{label}</label>
        {hint && <span className="text-2xs text-faint">{hint}</span>}
      </div>
      {children}
    </div>
  );
}
