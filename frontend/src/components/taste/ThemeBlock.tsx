import { themeLabel } from "@/lib/utils";
import type { Theme } from "@/types";

export function ThemeBlock({ theme }: { theme: Theme }) {
  return (
    <div className="py-7 border-t border-border first:border-t-0 first:pt-0">
      <div className="flex items-start justify-between gap-6">
        <h3 className="text-[15px] font-medium text-ink leading-snug">
          {themeLabel(theme.name)}
        </h3>
        {theme.evidence_film_titles.length > 0 && (
          <span className="text-xs text-faint text-right leading-relaxed shrink-0 max-w-[45%] pt-0.5">
            {theme.evidence_film_titles.slice(0, 3).join("  ·  ")}
          </span>
        )}
      </div>
      {theme.evidence_snippets[0] && (
        <div className="mt-3.5 pl-4 border-l-2 border-border">
          <p className="text-sm text-muted leading-[1.75] italic">
            {theme.evidence_snippets[0]}
          </p>
        </div>
      )}
    </div>
  );
}
