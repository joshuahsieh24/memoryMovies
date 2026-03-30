import Link from "next/link";

const SHAPES_ARCHIVE = [
  { name: "Saved films",         desc: "The anchor. What you chose to keep." },
  { name: "Personal notes",      desc: "What you wrote down after watching." },
  { name: "What stayed with you", desc: "The thing that wouldn't leave." },
  { name: "Why now",             desc: "Why this film at this moment in life." },
  { name: "Rewatches",           desc: "A film worth returning to is a signal." },
  { name: "Time",                desc: "When you watched matters." },
];

const NOT_THIS = [
  "A personality test or type system",
  "A recommendation engine",
  "A social network or watchlist app",
  "A way to explain your whole cinematic self",
  "Something that flatters you",
];

export default function AboutPage() {
  return (
    <div className="max-w-2xl mx-auto px-6">

      {/* ── Opening ── */}
      <div className="pt-16 pb-14 border-b border-border">
        <p className="label mb-8">Still</p>
        <h1 className="text-[26px] font-medium text-ink tracking-tight leading-[1.25] max-w-sm">
          A private archive for everything films leave behind.
        </h1>
        <p className="mt-6 text-sm text-muted leading-[1.8] max-w-md">
          Not a watchlist. Not a rating system. A place to notice what you notice —
          and over time, to see what that reveals.
        </p>
      </div>

      {/* ── What shapes it ── */}
      <div className="py-14 border-b border-border">
        <p className="label mb-8">What shapes the archive</p>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-x-10 gap-y-7">
          {SHAPES_ARCHIVE.map((item) => (
            <div key={item.name}>
              <p className="text-sm font-medium text-ink leading-snug">{item.name}</p>
              <p className="mt-1 text-xs text-muted leading-relaxed">{item.desc}</p>
            </div>
          ))}
        </div>
      </div>

      {/* ── What it is not ── inset block */}
      <div className="py-14 border-b border-border">
        <p className="label mb-8">What it is not</p>
        <div className="bg-surface rounded-xl px-6 py-6">
          <ul className="space-y-3.5">
            {NOT_THIS.map((item) => (
              <li key={item} className="flex items-start gap-3.5 text-sm text-muted leading-snug">
                <span className="text-faint mt-0.5 shrink-0 select-none">—</span>
                <span>{item}</span>
              </li>
            ))}
          </ul>
        </div>
        <p className="mt-6 text-xs text-faint leading-relaxed max-w-sm">
          These constraints are intentional. The archive works because it stays specific.
        </p>
      </div>

      {/* ── How it works ── method layer */}
      <div className="py-14 border-b border-border space-y-10">
        <p className="label">How it works</p>

        <div className="space-y-8 text-sm text-muted leading-[1.8]">

          <div className="space-y-2">
            <p className="text-sm font-medium text-ink">Film context</p>
            <p>
              Each film in the archive carries its TMDb metadata — title, genre, overview,
              cast. This is the structural layer: what the film is, who made it.
            </p>
          </div>

          <div className="space-y-2">
            <p className="text-sm font-medium text-ink">Personal context</p>
            <p>
              Your notes, reflections, and especially what stayed with you — these are
              encoded separately. They carry more weight than the film metadata. Two entries
              about entirely different films can sit close together if you wrote about them
              similarly.
            </p>
          </div>

          <div className="space-y-2">
            <p className="text-sm font-medium text-ink">Semantic similarity</p>
            <p>
              Each entry is encoded as a vector — a dense representation of meaning, not
              just keywords. This is compared against anchored theme descriptions to produce
              a score. The themes on the Taste page reflect the aggregate of these scores
              across your whole archive.
            </p>
            <div className="pl-4 border-l-2 border-border mt-4">
              <p className="text-xs text-muted italic leading-relaxed">
                Two entries about{" "}
                <em>"slow, contemplative films shot in long takes"</em> will sit close
                together in the archive even if they share no words.
              </p>
            </div>
          </div>

          <div className="space-y-2">
            <p className="text-sm font-medium text-ink">Resurfacing over time</p>
            <p>
              Memory Lane uses four strategies: anniversary (same week in past years),
              echo (semantically similar to something recent), forgotten (meaningful entries
              you haven't returned to), and seasonal (films that seem to recur in the same
              part of the year). It's retrieval — the archive handing something back.
            </p>
          </div>

        </div>
      </div>

      {/* ── Footer nav ── */}
      <div className="py-10">
        <div className="flex items-center gap-7">
          <Link href="/archive" className="text-xs text-faint hover:text-muted transition-colors">
            Archive
          </Link>
          <Link href="/taste" className="text-xs text-faint hover:text-muted transition-colors">
            Taste
          </Link>
          <Link href="/memory-lane" className="text-xs text-faint hover:text-muted transition-colors">
            Memory Lane
          </Link>
        </div>
      </div>

    </div>
  );
}
