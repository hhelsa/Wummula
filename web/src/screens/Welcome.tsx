import { useState } from "react";
import Logo from "../components/Logo";
import { t } from "../i18n";
import type { Lang } from "../types";

export default function Welcome({ lang, acknowledged, onStart }: { lang: Lang; acknowledged: boolean; onStart: () => void }) {
  const [ticked, setTicked] = useState(acknowledged);
  const other: Lang = lang === "lg" ? "en" : "lg";
  return (
    <main className="mx-auto flex min-h-full max-w-md flex-col justify-center px-6 py-10">
      <div className="animate-rise">
        <Logo size={56} />
        <h1 className="mt-8 text-3xl font-extrabold leading-tight">{t("welcomeTitle", lang)}</h1>
        <p className="mt-1 text-lg text-ink-soft">{t("welcomeTitle", other)}</p>
        <p className="mt-5 text-lg">{t("welcomeSub", lang)}</p>
        <p className="text-ink-soft">{t("welcomeSub", other)}</p>

        <div className="mt-8 rounded-3xl bg-sand p-5">
          <p className="font-semibold">{t("aiNote", lang)}</p>
          <p className="mt-1 text-sm text-ink-soft">{t("aiNote", other)}</p>
          <label className="mt-4 flex min-h-11 cursor-pointer items-center gap-3 font-bold">
            <input
              type="checkbox"
              checked={ticked}
              onChange={(e) => setTicked(e.target.checked)}
              className="h-6 w-6 accent-terracotta-deep"
            />
            {t("understand", lang)} / {t("understand", other)}
          </label>
        </div>

        <button
          onClick={onStart}
          disabled={!ticked}
          className="mt-6 min-h-14 w-full rounded-full bg-terracotta-deep text-lg font-extrabold text-white shadow-md transition enabled:hover:brightness-110 disabled:opacity-40"
        >
          {t("start", lang)}
        </button>
      </div>
    </main>
  );
}
