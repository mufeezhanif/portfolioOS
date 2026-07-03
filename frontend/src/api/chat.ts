const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";
const SESSION_KEY = "portfolioos_analytics_session";

export type ChatScope = "global" | "project";

export interface ChatRequest {
  conversation_id?: string;
  scope?: ChatScope;
  project_id?: string;
  message: string;
  persona?: string;
}

export interface ChatMeta {
  conversation_id: string;
  confidence: number;
  low_confidence: boolean;
  offer_handoff: boolean;
  budget_degraded: boolean;
}

function getSessionId(): string {
  let id = sessionStorage.getItem(SESSION_KEY);
  if (!id) {
    id = crypto.randomUUID();
    sessionStorage.setItem(SESSION_KEY, id);
  }
  return id;
}

function parseSseChunk(buffer: string): { events: { event: string; data: string }[]; rest: string } {
  const events: { event: string; data: string }[] = [];
  const parts = buffer.split("\n\n");
  const rest = parts.pop() ?? "";

  for (const part of parts) {
    if (!part.trim()) continue;
    let event = "message";
    let data = "";
    for (const line of part.split("\n")) {
      if (line.startsWith("event:")) event = line.slice(6).trim();
      if (line.startsWith("data:")) data += line.slice(5).trim();
    }
    if (data) events.push({ event, data });
  }
  return { events, rest };
}

export async function streamChat(
  body: ChatRequest,
  handlers: {
    onToken: (token: string) => void;
    onMeta: (meta: ChatMeta) => void;
    onError?: (message: string) => void;
  },
): Promise<void> {
  const response = await fetch(`${API_URL}/api/public/chat`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-Session-Id": getSessionId(),
    },
    body: JSON.stringify(body),
  });

  if (!response.ok) {
    const err = (await response.json().catch(() => null)) as {
      detail?: { error?: { message?: string } };
    } | null;
    handlers.onError?.(err?.detail?.error?.message ?? "Chat unavailable. Try the contact form.");
    return;
  }

  const reader = response.body?.getReader();
  if (!reader) {
    handlers.onError?.("No response stream.");
    return;
  }

  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    const parsed = parseSseChunk(buffer);
    buffer = parsed.rest;

    for (const evt of parsed.events) {
      if (evt.event === "token") {
        const payload = JSON.parse(evt.data) as { token: string };
        handlers.onToken(payload.token);
      }
      if (evt.event === "meta") {
        handlers.onMeta(JSON.parse(evt.data) as ChatMeta);
      }
    }
  }
}

export async function submitChatHandoff(payload: {
  conversation_id: string;
  email: string;
  persona?: string;
}): Promise<void> {
  const response = await fetch(`${API_URL}/api/public/chat/handoff`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-Session-Id": getSessionId(),
    },
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    throw new Error("Handoff failed");
  }
}
