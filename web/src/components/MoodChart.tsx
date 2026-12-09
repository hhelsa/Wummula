import { MOODS } from "../i18n";
import MoodFace from "./MoodFace";
import type { JournalEntry, Lang } from "../types";

// Small hand-drawn SVG line chart of mood score (1–5) for the last 14 entries with a mood.
export default function MoodChart({ entries, lang }: { entries: JournalEntry[]; lang: Lang }) {
  const points = entries
    .filter((e) => e.mood)
    .slice(0, 14)
    .reverse()
    .map((e) => ({ e, m: MOODS.find((m) => m.key === e.mood)! }));
  if (points.length < 2) return null;

  const W = 320, H = 140, padX = 28, padY = 16;
  const x = (i: number) => padX + (i * (W - padX - 10)) / (points.length - 1);
  const y = (score: number) => padY + ((5 - score) * (H - 2 * padY)) / 4;
  const path = points.map((p, i) => `${i ? "L" : "M"}${x(i).toFixed(1)},${y(p.m.score).toFixed(1)}`).join(" ");
  const label = points
    .map((p) => `${new Date(p.e.date).toLocaleDateString()}: ${lang === "lg" ? p.m.lg : p.m.en}`)
    .join("; ");

  return (
    <figure className="rounded-3xl bg-white/70 p-4">
      <svg viewBox={`0 0 ${W} ${H}`} className="w-full" role="img" aria-label={label}>
        {[1, 3, 5].map((s) => (
          <g key={s}>
            <line x1={padX} x2={W - 6} y1={y(s)} y2={y(s)} stroke="#E8D5BB" strokeDasharray="3 4" />
            <foreignObject x={0} y={y(s) - 10} width={20} height={20}><MoodFace mood={MOODS.find((m) => m.score === s)!.key} size={20} /></foreignObject>
          </g>
        ))}
        <path d={path} fill="none" stroke="#D9734E" strokeWidth="3" strokeLinejoin="round" strokeLinecap="round" />
        {points.map((p, i) => (
          <circle key={p.e.id} cx={x(i)} cy={y(p.m.score)} r="4.5" fill="#FBF5EC" stroke="#A9502D" strokeWidth="2.5" />
        ))}
      </svg>
    </figure>
  );
}
