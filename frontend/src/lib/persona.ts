export type Persona = "recruiter" | "client" | "developer" | "unknown";

const STORAGE_KEY = "portfolioos_persona";

export function getStoredPersona(): Persona {
  const raw = sessionStorage.getItem(STORAGE_KEY);
  if (raw === "recruiter" || raw === "client" || raw === "developer") return raw;
  return "unknown";
}

export function setStoredPersona(persona: Persona): void {
  if (persona === "unknown") {
    sessionStorage.removeItem(STORAGE_KEY);
    return;
  }
  sessionStorage.setItem(STORAGE_KEY, persona);
}

function personaFromReferrer(referrer: string): Persona | null {
  const lower = referrer.toLowerCase();
  if (lower.includes("linkedin.com")) return "recruiter";
  if (lower.includes("news.ycombinator.com") || lower.includes("github.com")) return "developer";
  if (lower.includes("google.") && window.location.search.includes("services")) return "client";
  return null;
}

function personaFromUtm(): Persona | null {
  const params = new URLSearchParams(window.location.search);
  const source = (params.get("utm_source") ?? "").toLowerCase();
  if (source.includes("linkedin")) return "recruiter";
  if (source.includes("github") || source.includes("hn") || source.includes("ycombinator"))
    return "developer";
  if (source.includes("google") || params.get("utm_campaign") === "services") return "client";
  return null;
}

export function detectPersona(): Persona {
  const fromUtm = personaFromUtm();
  if (fromUtm) {
    setStoredPersona(fromUtm);
    return fromUtm;
  }

  const referrer = document.referrer;
  if (referrer) {
    const fromRef = personaFromReferrer(referrer);
    if (fromRef) {
      setStoredPersona(fromRef);
      return fromRef;
    }
  }

  return getStoredPersona();
}

export function recordPersonaSignal(
  signal: "resume_click" | "services_dwell" | "case_study_click",
): void {
  if (signal === "resume_click") setStoredPersona("recruiter");
  if (signal === "services_dwell") setStoredPersona("client");
  if (signal === "case_study_click") setStoredPersona("developer");
}

export interface HeroCta {
  primary: { label: string; href: string };
  secondary?: { label: string; href: string };
}

export function getHeroCta(persona: Persona, settings: Record<string, unknown>): HeroCta {
  const social = (settings.social ?? {}) as Record<string, string>;
  const resumeUrl = String(settings.resume_url ?? "#");
  const calendlyUrl = String(settings.calendly_url ?? "#");

  switch (persona) {
    case "recruiter":
      return {
        primary: { label: "Download Resume + Book a Call", href: resumeUrl },
        secondary: { label: "Book a Call", href: calendlyUrl },
      };
    case "client":
      return {
        primary: { label: "Discuss Your Project", href: calendlyUrl },
        secondary: { label: "View Services", href: "#services" },
      };
    case "developer":
      return {
        primary: { label: "Read the Engineering Deep-Dives", href: "#projects" },
        secondary: { label: "GitHub", href: social.github ?? "#" },
      };
    default: {
      const hero = (settings.hero ?? {}) as Record<string, string>;
      return {
        primary: {
          label: hero.cta_primary ?? "View Work",
          href: "#projects",
        },
        secondary: hero.cta_secondary ? { label: hero.cta_secondary, href: "#contact" } : undefined,
      };
    }
  }
}
