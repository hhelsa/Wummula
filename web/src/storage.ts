// All Wummula browser data lives under the "wummula." prefix in localStorage.
// Journal entries are NEVER sent to the server.
import type { JournalEntry, Lang, Mood } from "./types";

const PREFIX = "wummula.";
export const KEYS = {
  ack: PREFIX + "ack",
  lang: PREFIX + "lang",
  journal: PREFIX + "journal.v1",
} as const;

function read<T>(key: string, fallback: T): T {
  try {
    const raw = localStorage.getItem(key);
    return raw === null ? fallback : (JSON.parse(raw) as T);
  } catch {
    return fallback;
  }
}

function write(key: string, value: unknown): void {
  try {
    localStorage.setItem(key, JSON.stringify(value));
  } catch {
    /* storage full or blocked: fail quietly */
  }
}

export const getAck = () => read<boolean>(KEYS.ack, false);
export const setAck = () => write(KEYS.ack, true);
export const getLang = (): Lang => (read<string>(KEYS.lang, "lg") === "en" ? "en" : "lg");
export const setLang = (lang: Lang) => write(KEYS.lang, lang);

export function loadJournal(): JournalEntry[] {
  const entries = read<unknown>(KEYS.journal, []);
  if (!Array.isArray(entries)) return [];
  return entries
    .filter((e): e is JournalEntry => !!e && typeof e === "object" && typeof (e as JournalEntry).date === "string")
    .sort((a, b) => b.date.localeCompare(a.date));
}

export function addJournalEntry(mood: Mood | null, note: string, now: Date = new Date()): JournalEntry {
  const entry: JournalEntry = {
    id: `${now.getTime()}-${Math.random().toString(36).slice(2, 8)}`,
    date: now.toISOString(),
    mood,
    note: note.trim().slice(0, 2000),
  };
  write(KEYS.journal, [entry, ...loadJournal()]);
  return entry;
}

export function deleteAllData(): void {
  const keys: string[] = [];
  for (let i = 0; i < localStorage.length; i++) {
    const k = localStorage.key(i);
    if (k && k.startsWith(PREFIX)) keys.push(k);
  }
  keys.forEach((k) => localStorage.removeItem(k));
}
