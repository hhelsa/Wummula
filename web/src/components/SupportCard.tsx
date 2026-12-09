import { isCallable } from "../api";
import { t } from "../i18n";
import { HeartIcon, PhoneIcon } from "./Icons";
import type { Lang, Resource } from "../types";

interface Props {
  resources: Resource[];
  lang: Lang;
  error?: boolean;
}

export default function SupportCard({ resources, lang, error }: Props) {
  return (
    <section
      aria-label={t("supportTitle", lang)}
      className="animate-rise rounded-3xl border border-sage/50 bg-sage-soft p-5 text-ink shadow-sm"
    >
      <div className="flex items-start gap-3">
        <span className="mt-0.5 flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-white text-terracotta-deep"><HeartIcon /></span>
        <div>
          <h3 className="text-lg font-extrabold text-forest">{t("supportTitle", lang)}</h3>
          <p className="mt-1 font-semibold">{t("notAlone", lang)}</p>
        </div>
      </div>

      {error && <p className="mt-3 text-sm text-ink-soft">{t("resourcesError", lang)}</p>}

      <ul className="mt-4 space-y-3">
        {resources.map((r) => {
          const callable = isCallable(r);
          return (
            <li key={r.id} className="rounded-2xl bg-white/80 p-4">
              <p className="font-bold">{lang === "lg" ? r.name_lg : r.name_en}</p>
              {(lang === "lg" ? r.description_lg : r.description_en) && (
                <p className="text-sm text-ink-soft">{lang === "lg" ? r.description_lg : r.description_en}</p>
              )}
              <div className="mt-2 flex flex-wrap items-center gap-2">
                {callable ? (
                  <a
                    href={`tel:${r.phone.replace(/\s/g, "")}`}
                    className="inline-flex min-h-11 items-center gap-2 rounded-full bg-forest px-5 font-bold text-white"
                  >
                    <PhoneIcon size={18} /> {t("call", lang)} {r.phone}
                  </a>
                ) : (
                  <>
                    <span className="font-mono text-sm">{r.phone}</span>
                    <span className="rounded-full bg-terracotta/15 px-2.5 py-1 text-xs font-bold text-terracotta-deep">
                      {t("notVerified", lang)}
                    </span>
                  </>
                )}
                {r.hours && r.hours !== "PLACEHOLDER" && <span className="text-sm text-ink-soft">{r.hours}</span>}
              </div>
            </li>
          );
        })}
      </ul>
      <p className="mt-4 text-sm font-semibold text-forest">{t("emergencyLine", lang)}</p>
    </section>
  );
}
