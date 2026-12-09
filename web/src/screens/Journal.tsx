import { useState } from "react";
import { TrashIcon } from "../components/Icons";
import MoodChart from "../components/MoodChart";
import MoodFace from "../components/MoodFace";
import { MOODS, t } from "../i18n";
import { deleteAllData, loadJournal } from "../storage";
import type { Lang } from "../types";

export default function Journal({ lang, onDeleted }: { lang: Lang; onDeleted: () => void }) {
  const [entries, setEntries] = useState(loadJournal);
  const [deleted, setDeleted] = useState(false);

  function handleDelete() {
    if (!window.confirm(t("deleteConfirm", lang))) return;
    deleteAllData();
    setEntries([]);
    setDeleted(true);
    onDeleted();
  }

  return (
    <main className="mx-auto w-full max-w-2xl flex-1 space-y-5 px-4 py-6">
      <h1 className="text-2xl font-extrabold">{t("journalTitle", lang)}</h1>
      <p className="text-sm text-ink-soft">{t("reflectHint", lang)}</p>

      {entries.some((e) => e.mood) && (
        <section>
          <h2 className="mb-2 font-bold">{t("moodOverTime", lang)}</h2>
          <MoodChart entries={entries} lang={lang} />
        </section>
      )}

      {entries.length === 0 ? (
        <p className="rounded-3xl bg-sand p-5 text-ink-soft">{deleted ? t("deleted", lang) : t("journalEmpty", lang)}</p>
      ) : (
        <ul className="space-y-3">
          {entries.map((e) => {
            const m = MOODS.find((x) => x.key === e.mood);
            return (
              <li key={e.id} className="rounded-3xl bg-white p-4 shadow-sm">
                <div className="flex items-center gap-3">
                  {m ? <MoodFace mood={m.key} size={36} /> : <span className="h-9 w-9 rounded-full bg-sand" />}
                  <div>
                    <p className="font-bold">{m ? (lang === "lg" ? m.lg : m.en) : t("noMood", lang)}</p>
                    <p className="text-xs text-ink-soft">
                      {new Date(e.date).toLocaleString(lang === "lg" ? "en-UG" : undefined, { dateStyle: "medium", timeStyle: "short" })}
                    </p>
                  </div>
                </div>
                {e.note && <p className="mt-2 whitespace-pre-line">{e.note}</p>}
              </li>
            );
          })}
        </ul>
      )}

      <button onClick={handleDelete} className="inline-flex min-h-11 items-center gap-2 rounded-full border border-terracotta-deep/50 px-5 font-bold text-terracotta-deep hover:bg-terracotta/10">
        <TrashIcon size={18} /> {t("deleteAll", lang)}
      </button>
    </main>
  );
}
