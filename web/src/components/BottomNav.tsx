import type { ReactNode } from "react";
import { t } from "../i18n";
import { ChatIcon, JournalIcon, LeafIcon } from "./Icons";
import type { Lang } from "../types";

export type Tab = "chat" | "journal" | "about";

export default function BottomNav({ tab, lang, onTab }: { tab: Tab; lang: Lang; onTab: (t: Tab) => void }) {
  const items: { key: Tab; icon: ReactNode; label: string }[] = [
    { key: "chat", icon: <ChatIcon />, label: t("navChat", lang) },
    { key: "journal", icon: <JournalIcon />, label: t("navJournal", lang) },
    { key: "about", icon: <LeafIcon />, label: t("navAbout", lang) },
  ];
  return (
    <nav className="sticky bottom-0 z-30 border-t border-sand-deep/60 bg-cream/95 pb-[env(safe-area-inset-bottom)] backdrop-blur">
      <ul className="mx-auto flex max-w-2xl">
        {items.map((it) => (
          <li key={it.key} className="flex-1">
            <button
              onClick={() => onTab(it.key)}
              aria-current={tab === it.key ? "page" : undefined}
              className={`flex min-h-14 w-full flex-col items-center justify-center gap-0.5 text-xs font-bold ${
                tab === it.key ? "text-terracotta-deep" : "text-ink-soft"
              }`}
            >
              {it.icon}
              {it.label}
            </button>
          </li>
        ))}
      </ul>
    </nav>
  );
}
