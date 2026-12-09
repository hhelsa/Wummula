import type { ChatResponse, ChatTurn, Mood, Resource } from "./types";

const BASE = (import.meta.env.VITE_API_BASE as string | undefined) ?? "";

export class ApiError extends Error {
  resources: Resource[];
  constructor(message: string, resources: Resource[] = []) {
    super(message);
    this.resources = resources;
  }
}

export async function sendChat(message: string, history: ChatTurn[], mood: Mood | null): Promise<ChatResponse> {
  let res: Response;
  try {
    res = await fetch(`${BASE}/api/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, history, mood }),
    });
  } catch {
    throw new ApiError("network");
  }
  const body = await res.json().catch(() => null);
  if (!res.ok || !body) throw new ApiError(`http_${res.status}`, body?.resources ?? []);
  return body as ChatResponse;
}

let resourcesCache: Promise<Resource[]> | null = null;

export function fetchResources(): Promise<Resource[]> {
  resourcesCache ??= fetch(`${BASE}/api/resources`)
    .then((r) => (r.ok ? r.json() : Promise.reject(new Error(String(r.status)))))
    .then((b) => b.resources as Resource[])
    .catch((e) => {
      resourcesCache = null;
      throw e;
    });
  return resourcesCache;
}

export function isCallable(r: Resource): boolean {
  return r.verified && /^[+\d][\d\s-]{1,}$/.test(r.phone.trim());
}
