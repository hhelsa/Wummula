import MoodFace from "../components/MoodFace";
import { MOODS, t } from "../i18n";
import type { Lang, Mood } from "../types";

export default function MoodCheckIn({ lang, onPick }: { lang: Lang; onPick: (m: Mood | null) => void }) {
  const other: Lang = lang === "lg" ? "en" : "lg";
  return (
    <main className="mx-auto flex max-w-md flex-1 flex-col justify-center px-6 py-10">
      <div className="animate-rise">
        <h1 className="text-3xl font-extrabold">{t("moodTitle", lang)}</h1>
        <p className="mt-1 text-ink-soft">{t("moodTitle", other)}</p>
        <ul className="mt-8 grid grid-cols-1 gap-3">
          {MOODS.map((m) => (
            <li key={m.key}>
              <button
                onClick={() => onPick(m.key)}
                className="flex min-h-16 w-full items-center gap-4 rounded-3xl bg-white px-5 text-left shadow-sm transition hover:bg-sand active:scale-[0.99]"
              >
                <MoodFace mood={m.key} size={44} />
                <span>
                  <span className="block text-lg font-bold">{lang === "lg" ? m.lg : m.en}</span>
                  <span className="block text-sm text-ink-soft">{lang === "lg" ? m.en : m.lg}</span>
                </span>
              </button>
            </li>
          ))}
        </ul>
        <button onClick={() => onPick(null)} className="mt-6 min-h-11 w-full rounded-full font-bold text-ink-soft hover:bg-sand">
          {t("skip", lang)}
        </button>
      </div>
    </main>
  );
}
