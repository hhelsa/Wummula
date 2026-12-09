import { t } from "../i18n";
import type { Lang } from "../types";

export type Tab = "chat" | "journal" | "about";

export default function BottomNav({ tab, lang, onTab }: { tab: Tab; lang: Lang; onTab: (t: Tab) => void }) {
  const items: { key: Tab; icon: string; label: string }[] = [
    { key: "chat", icon: "💬", label: t("navChat", lang) },
    { key: "journal", icon: "📔", label: t("navJournal", lang) },
    { key: "about", icon: "🌿", label: t("navAbout", lang) },
  ];
  return (
    <nav className="sticky bottom-0 z-30 border-t border-sand-deep/60 bg-cream/95 pb-[env(safe-area-inset-bottom)] backdrop-blur">
      <ul className="mx-auto flex max-w-2xl">
        {items.map((it) => (
          <li key={it.key} className="flex-1">
            <button
              onClick={() => onTab(it.key)}
              aria-current={tab === it.key ? "page" : undefined}
              className={`flex min-h-14 w-full flex-col items-center justify-center text-xs font-bold ${
                tab === it.key ? "text-terracotta-deep" : "text-ink-soft"
              }`}
            >
              <span aria-hidden="true" className="text-lg">{it.icon}</span>
              {it.label}
            </button>
          </li>
        ))}
      </ul>
    </nav>
  );
}
