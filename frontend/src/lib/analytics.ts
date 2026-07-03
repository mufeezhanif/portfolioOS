import { detectPersona, getStoredPersona } from "@/lib/persona";

const SESSION_KEY = "portfolioos_analytics_session";
const QUEUE_KEY = "portfolioos_analytics_queue";
const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

export type AnalyticsEventType =
  | "pageview"
  | "section_view"
  | "time_on_page"
  | "click"
  | "scroll_depth";

interface AnalyticsEvent {
  session_id: string;
  event_type: AnalyticsEventType | string;
  path?: string;
  referrer?: string;
  duration_ms?: number;
  persona?: string;
  metadata?: Record<string, unknown>;
}

function getSessionId(): string {
  let id = sessionStorage.getItem(SESSION_KEY);
  if (!id) {
    id = crypto.randomUUID();
    sessionStorage.setItem(SESSION_KEY, id);
  }
  return id;
}

function enqueue(event: AnalyticsEvent): void {
  const raw = sessionStorage.getItem(QUEUE_KEY);
  const queue: AnalyticsEvent[] = raw ? (JSON.parse(raw) as AnalyticsEvent[]) : [];
  queue.push(event);
  sessionStorage.setItem(QUEUE_KEY, JSON.stringify(queue.slice(-50)));
}

function flushQueue(): void {
  const raw = sessionStorage.getItem(QUEUE_KEY);
  if (!raw) return;
  const events = JSON.parse(raw) as AnalyticsEvent[];
  if (events.length === 0) return;

  const body = JSON.stringify({ events });
  const url = `${API_URL}/api/public/events`;
  const sent = navigator.sendBeacon(url, new Blob([body], { type: "application/json" }));
  if (sent) sessionStorage.removeItem(QUEUE_KEY);
}

export function trackEvent(
  eventType: AnalyticsEventType | string,
  metadata: Record<string, unknown> = {},
): void {
  enqueue({
    session_id: getSessionId(),
    event_type: eventType,
    path: window.location.pathname,
    referrer: document.referrer || undefined,
    persona: getStoredPersona(),
    metadata,
  });
  flushQueue();
}

export function trackPageview(): void {
  trackEvent("pageview", { title: document.title });
}

export function trackClick(target: string, label?: string): void {
  trackEvent("click", { target, label });
}

let pageStart = Date.now();
let maxScrollDepth = 0;

export function initAnalytics(): void {
  detectPersona();
  trackPageview();
  pageStart = Date.now();

  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "hidden") {
      trackEvent("time_on_page", { duration_ms: Date.now() - pageStart });
      flushQueue();
    }
  });

  window.addEventListener("beforeunload", () => {
    trackEvent("time_on_page", { duration_ms: Date.now() - pageStart });
    flushQueue();
  });

  window.addEventListener(
    "scroll",
    () => {
      const scrollable = document.documentElement.scrollHeight - window.innerHeight;
      if (scrollable <= 0) return;
      const depth = Math.round((window.scrollY / scrollable) * 100);
      if (depth > maxScrollDepth && depth % 25 === 0) {
        maxScrollDepth = depth;
        trackEvent("scroll_depth", { depth });
      }
    },
    { passive: true },
  );

  document.addEventListener(
    "click",
    (e) => {
      const el = (e.target as HTMLElement).closest("a,button");
      if (!el) return;
      const href = el.getAttribute("href") ?? "";
      const label = el.textContent?.trim().slice(0, 80) ?? "";
      if (href.includes("resume") || label.toLowerCase().includes("resume")) {
        trackClick("resume", label);
      } else if (href.includes("calendly")) {
        trackClick("calendly", label);
      } else if (href.includes("github.com")) {
        trackClick("github", label);
      } else if (href.includes("demo") || label.toLowerCase().includes("demo")) {
        trackClick("demo", label);
      }
    },
    true,
  );

  window.setInterval(flushQueue, 15_000);
}

export function observeSection(id: string, onView: () => void): () => void {
  const el = document.getElementById(id);
  if (!el || !("IntersectionObserver" in window)) return () => undefined;

  const observer = new IntersectionObserver(
    (entries) => {
      for (const entry of entries) {
        if (entry.isIntersecting) {
          onView();
          observer.disconnect();
        }
      }
    },
    { threshold: 0.35 },
  );
  observer.observe(el);
  return () => observer.disconnect();
}
