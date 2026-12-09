import { describe, expect, it } from "vitest";
import { KEYS, addJournalEntry, deleteAllData, getAck, loadJournal, setAck } from "../storage";

describe("journal storage", () => {
  it("saves and reloads entries newest first", () => {
    addJournalEntry("low", " first note ", new Date("2026-01-01T10:00:00Z"));
    addJournalEntry("good", "", new Date("2026-01-02T10:00:00Z"));
    const entries = loadJournal();
    expect(entries).toHaveLength(2);
    expect(entries[0].mood).toBe("good");
    expect(entries[1].note).toBe("first note");
  });

  it("survives corrupted storage", () => {
    localStorage.setItem(KEYS.journal, "{not json");
    expect(loadJournal()).toEqual([]);
    localStorage.setItem(KEYS.journal, JSON.stringify({ a: 1 }));
    expect(loadJournal()).toEqual([]);
  });

  it("delete all removes only Wummula data", () => {
    addJournalEntry("okay", "x");
    setAck();
    localStorage.setItem("other.app", "keep");
    deleteAllData();
    expect(loadJournal()).toEqual([]);
    expect(getAck()).toBe(false);
    expect(localStorage.getItem("other.app")).toBe("keep");
  });
});
