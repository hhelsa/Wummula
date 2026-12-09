export type Lang = "lg" | "en";
export type Mood = "great" | "good" | "okay" | "low" | "very_low";

export interface Resource {
  id: string;
  name_lg: string;
  name_en: string;
  phone: string;
  hours?: string;
  description_lg?: string;
  description_en?: string;
  verified: boolean;
}

export interface ChatTurn {
  role: "user" | "assistant";
  content: string;
}

export interface ChatResponse {
  reply: string;
  crisis: boolean;
  crisis_source: string | null;
  resources: Resource[];
  disclaimer: { lg: string; en: string } | null;
  fallback: boolean;
  retrieval_matched: boolean;
}

export interface JournalEntry {
  id: string;
  date: string; // ISO
  mood: Mood | null;
  note: string;
}
