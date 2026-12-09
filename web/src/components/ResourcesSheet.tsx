import { useEffect, useRef, useState } from "react";
import { fetchResources } from "../api";
import { t } from "../i18n";
import type { Lang, Resource } from "../types";
import SupportCard from "./SupportCard";

export default function ResourcesSheet({ lang, onClose }: { lang: Lang; onClose: () => void }) {
  const [resources, setResources] = useState<Resource[]>([]);
  const [error, setError] = useState(false);
  const closeRef = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    closeRef.current?.focus();
    fetchResources().then(setResources).catch(() => setError(true));
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && onClose();
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose]);

  return (
    <div className="fixed inset-0 z-50 flex items-end justify-center sm:items-center" role="dialog" aria-modal="true" aria-label={t("getHelp", lang)}>
      <div aria-hidden="true" className="absolute inset-0 bg-ink/30" onClick={onClose} />
      <div className="animate-rise relative max-h-[88dvh] w-full max-w-lg overflow-y-auto rounded-t-3xl bg-cream p-4 pb-8 shadow-xl sm:rounded-3xl">
        <div className="mb-3 flex justify-end">
          <button ref={closeRef} onClick={onClose} className="min-h-11 rounded-full px-4 font-bold text-ink-soft hover:bg-sand">
            {t("close", lang)} ✕
          </button>
        </div>
        <SupportCard resources={resources} lang={lang} error={error} />
      </div>
    </div>
  );
}
