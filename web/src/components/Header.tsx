import { t } from "../i18n";
import type { Lang } from "../types";
import Logo from "./Logo";

interface Props {
  lang: Lang;
  onLang: (l: Lang) => void;
  onHelp: () => void;
}

export default function Header({ lang, onLang, onHelp }: Props) {
  return (
    <header className="sticky top-0 z-30 border-b border-sand-deep/60 bg-cream/90 backdrop-blur">
      <div className="mx-auto flex max-w-2xl items-center justify-between gap-2 px-4 py-2.5">
        <Logo size={32} />
        <div className="flex items-center gap-2">
          <div className="flex rounded-full bg-sand p-0.5 text-sm font-bold" role="group" aria-label="Language">
            {(["lg", "en"] as const).map((l) => (
              <button
                key={l}
                onClick={() => onLang(l)}
                aria-pressed={lang === l}
                className={`min-h-9 rounded-full px-3 ${lang === l ? "bg-white text-ink shadow-sm" : "text-ink-soft"}`}
              >
                {l === "lg" ? "LG" : "EN"}
              </button>
            ))}
          </div>
          <button
            onClick={onHelp}
            className="min-h-10 rounded-full bg-terracotta-deep px-3.5 text-sm font-extrabold text-white shadow-sm hover:brightness-110"
          >
            {t("getHelp", lang)}
          </button>
        </div>
      </div>
    </header>
  );
}
