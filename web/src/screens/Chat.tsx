import { useEffect, useRef, useState } from "react";
import { ApiError, sendChat } from "../api";
import { PenIcon } from "../components/Icons";
import MoodFace from "../components/MoodFace";
import SupportCard from "../components/SupportCard";
import TypingIndicator from "../components/TypingIndicator";
import { MOODS, STARTERS, t } from "../i18n";
import { addJournalEntry } from "../storage";
import type { ChatTurn, Lang, Mood, Resource } from "../types";

interface Msg {
  id: number;
  role: "user" | "assistant";
  content: string;
  crisis?: boolean;
  resources?: Resource[];
  disclaimer?: { lg: string; en: string } | null;
  error?: boolean;
}

interface Props {
  lang: Lang;
  mood: Mood | null;
  onSavedReflection: () => void;
  onNewChat: () => void;
}

let nextId = 1;

export default function Chat({ lang, mood, onSavedReflection, onNewChat }: Props) {
  const [msgs, setMsgs] = useState<Msg[]>([]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [reflecting, setReflecting] = useState(false);
  const [note, setNote] = useState("");
  const [reflectMood, setReflectMood] = useState<Mood | null>(mood);
  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    endRef.current?.scrollIntoView?.({ behavior: "smooth", block: "end" });
  }, [msgs, busy, reflecting]);

  async function send(text: string) {
    const message = text.trim();
    if (!message || busy) return;
    const history: ChatTurn[] = msgs.filter((m) => !m.error).map((m) => ({ role: m.role, content: m.content }));
    setMsgs((prev) => [...prev.filter((m) => !m.error), { id: nextId++, role: "user", content: message }]);
    setInput("");
    setBusy(true);
    try {
      const r = await sendChat(message, history, mood);
      setMsgs((prev) => [
        ...prev,
        { id: nextId++, role: "assistant", content: r.reply, crisis: r.crisis, resources: r.resources, disclaimer: r.disclaimer },
      ]);
    } catch (e) {
      const resources = e instanceof ApiError ? e.resources : [];
      setMsgs((prev) => [...prev, { id: nextId++, role: "assistant", content: t("errorMsg", lang), error: true, resources }]);
    } finally {
      setBusy(false);
    }
  }

  function retryLast() {
    const lastUser = [...msgs].reverse().find((m) => m.role === "user");
    if (!lastUser) return;
    setMsgs((prev) => {
      const withoutErr = prev.filter((m) => !m.error);
      const idx = withoutErr.lastIndexOf(lastUser);
      return withoutErr.slice(0, idx);
    });
    void send(lastUser.content);
  }

  function saveReflection() {
    addJournalEntry(reflectMood, note);
    setReflecting(false);
    setNote("");
    onSavedReflection();
  }

  const hasReply = msgs.some((m) => m.role === "assistant" && !m.error);

  return (
    <main className="mx-auto flex w-full max-w-2xl flex-1 flex-col">
      <div className="flex-1 space-y-4 px-4 py-5" aria-live="polite">
        {msgs.length === 0 && (
          <div className="animate-rise">
            <p className="text-center text-sm text-ink-soft">{t("replyLangNote", lang)}</p>
            <p className="mt-6 font-bold">{t("startersTitle", lang)}</p>
            <div className="mt-3 flex flex-wrap gap-2">
              {STARTERS.map((s) => (
                <button
                  key={s.lg}
                  onClick={() => send(s.lg)}
                  className="rounded-2xl border border-sand-deep bg-white px-4 py-2.5 text-left shadow-sm transition hover:border-terracotta"
                >
                  <span className="block font-bold">{s.lg}</span>
                  <span className="block text-xs text-ink-soft">{s.en}</span>
                </button>
              ))}
            </div>
          </div>
        )}

        {msgs.map((m) => (
          <div key={m.id} className="animate-rise space-y-3">
            {m.disclaimer && (
              <p className="mx-auto max-w-md rounded-2xl bg-sand px-4 py-2 text-center text-xs text-ink-soft">
                {m.disclaimer[lang]}
              </p>
            )}
            <div className={`flex ${m.role === "user" ? "justify-end" : "justify-start"}`}>
              <div
                className={`max-w-[85%] whitespace-pre-line rounded-3xl px-4 py-3 shadow-sm ${
                  m.role === "user"
                    ? "rounded-br-md bg-terracotta-deep text-white"
                    : m.error
                      ? "rounded-bl-md border border-terracotta/40 bg-white"
                      : "rounded-bl-md bg-white"
                }`}
              >
                {m.content}
                {m.error && (
                  <button onClick={retryLast} className="mt-2 block min-h-10 rounded-full bg-sand px-4 text-sm font-bold">
                    {t("retry", lang)}
                  </button>
                )}
              </div>
            </div>
            {(m.crisis || (m.error && m.resources && m.resources.length > 0)) && (
              <SupportCard resources={m.resources ?? []} lang={lang} />
            )}
          </div>
        ))}

        {busy && <TypingIndicator label="…" />}

        {hasReply && !busy && !reflecting && (
          <div className="flex justify-center gap-2 pt-2">
            <button onClick={() => setReflecting(true)} className="inline-flex min-h-11 items-center gap-2 rounded-full bg-sage-soft px-4 text-sm font-bold text-forest">
              <PenIcon size={18} /> {t("reflect", lang)}
            </button>
            <button onClick={onNewChat} className="min-h-11 rounded-full px-4 text-sm font-bold text-ink-soft hover:bg-sand">
              {t("newChat", lang)}
            </button>
          </div>
        )}

        {reflecting && (
          <form
            className="animate-rise rounded-3xl bg-white p-5 shadow-sm"
            onSubmit={(e) => {
              e.preventDefault();
              saveReflection();
            }}
          >
            <h2 className="font-extrabold">{t("reflectTitle", lang)}</h2>
            <p className="text-sm text-ink-soft">{t("reflectHint", lang)}</p>
            <div className="mt-3 flex justify-between" role="radiogroup" aria-label={t("moodTitle", lang)}>
              {MOODS.map((m) => (
                <button
                  type="button"
                  key={m.key}
                  role="radio"
                  aria-checked={reflectMood === m.key}
                  aria-label={lang === "lg" ? m.lg : m.en}
                  onClick={() => setReflectMood(m.key)}
                  className={`flex h-12 w-12 items-center justify-center rounded-full transition ${reflectMood === m.key ? "bg-sand ring-2 ring-terracotta" : "opacity-70 hover:opacity-100"}`}
                >
                  <MoodFace mood={m.key} size={36} />
                </button>
              ))}
            </div>
            <textarea
              value={note}
              onChange={(e) => setNote(e.target.value)}
              maxLength={2000}
              rows={3}
              placeholder={t("notePlaceholder", lang)}
              className="mt-3 w-full rounded-2xl border border-sand-deep bg-cream p-3"
            />
            <div className="mt-3 flex justify-end gap-2">
              <button type="button" onClick={() => setReflecting(false)} className="min-h-11 rounded-full px-4 font-bold text-ink-soft">
                {t("cancel", lang)}
              </button>
              <button type="submit" className="min-h-11 rounded-full bg-forest px-5 font-bold text-white">
                {t("save", lang)}
              </button>
            </div>
          </form>
        )}
        <div ref={endRef} />
      </div>

      <form
        className="sticky bottom-[calc(3.5rem+env(safe-area-inset-bottom))] border-t border-sand-deep/60 bg-cream/95 px-3 py-3 backdrop-blur"
        onSubmit={(e) => {
          e.preventDefault();
          void send(input);
        }}
      >
        <div className="flex items-end gap-2">
          <label htmlFor="chat-input" className="sr-only">{t("chatPlaceholder", lang)}</label>
          <textarea
            id="chat-input"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter" && !e.shiftKey) {
                e.preventDefault();
                void send(input);
              }
            }}
            rows={1}
            maxLength={1000}
            placeholder={t("chatPlaceholder", lang)}
            className="max-h-32 min-h-12 flex-1 resize-none rounded-3xl border border-sand-deep bg-white px-4 py-3"
          />
          <button
            type="submit"
            disabled={busy || !input.trim()}
            className="min-h-12 rounded-full bg-terracotta-deep px-5 font-extrabold text-white disabled:opacity-40"
          >
            {t("send", lang)}
          </button>
        </div>
      </form>
    </main>
  );
}
