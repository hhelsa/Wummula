import type { Mood } from "../types";

// Original illustrated mood faces in Wummula's palette (warm sun → cool dusk).
const STYLE: Record<Mood, { face: string; rim: string; mouth: string; blush?: boolean; brows?: string; tear?: boolean }> = {
  great: { face: "#F2B15A", rim: "#D9913A", mouth: "M21 37 Q32 50 43 37 Z", blush: true },
  good: { face: "#F4C99A", rim: "#E0A875", mouth: "M22 38 Q32 46 42 38", blush: true },
  okay: { face: "#EADCC6", rim: "#D3BFA2", mouth: "M23 40 L41 40" },
  low: { face: "#C9D6C4", rim: "#A7BBA2", mouth: "M23 43 Q32 37 41 43", brows: "M18 23 L26 21 M46 23 L38 21" },
  very_low: { face: "#BAC7D3", rim: "#98A9B8", mouth: "M22 44 Q32 35 42 44", brows: "M18 25 L26 20 M46 25 L38 20", tear: true },
};

export default function MoodFace({ mood, size = 40, className = "" }: { mood: Mood; size?: number; className?: string }) {
  const s = STYLE[mood];
  const filled = mood === "great";
  return (
    <svg width={size} height={size} viewBox="0 0 64 64" aria-hidden="true" className={className}>
      <circle cx="32" cy="32" r="28" fill={s.face} stroke={s.rim} strokeWidth="2.5" />
      {s.blush && (
        <>
          <ellipse cx="17" cy="36" rx="5" ry="3" fill="#E07A5F" opacity="0.35" />
          <ellipse cx="47" cy="36" rx="5" ry="3" fill="#E07A5F" opacity="0.35" />
        </>
      )}
      {mood === "great" ? (
        <path d="M19 28 Q23 23 27 28 M37 28 Q41 23 45 28" fill="none" stroke="#3A2E28" strokeWidth="3" strokeLinecap="round" />
      ) : (
        <>
          <ellipse cx="23" cy="29" rx="2.8" ry="3.4" fill="#3A2E28" />
          <ellipse cx="41" cy="29" rx="2.8" ry="3.4" fill="#3A2E28" />
        </>
      )}
      {s.brows && <path d={s.brows} fill="none" stroke="#3A2E28" strokeWidth="2.5" strokeLinecap="round" />}
      <path
        d={s.mouth}
        fill={filled ? "#8A3A22" : "none"}
        stroke="#3A2E28"
        strokeWidth="3"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      {s.tear && <path d="M44 34 Q47 40 44 42 Q41 40 44 34 Z" fill="#7FA7C9" />}
    </svg>
  );
}
