import { Section } from "@/features/public/components/Section";
import { Badge } from "@/components/ui/badge";

interface LiveStatusSectionProps {
  settings: Record<string, unknown>;
}

export function LiveStatusSection({ settings }: LiveStatusSectionProps) {
  const live = (settings.live_status ?? {}) as Record<string, unknown>;
  const availability = String(settings.availability ?? "available");

  if (!live.enabled && !live.message) return null;

  const chipLabel =
    availability === "available"
      ? "Available"
      : availability === "busy"
        ? "Limited availability"
        : "Open to chat";

  return (
    <Section id="status" className="py-0">
      <div className="flex flex-col gap-3 rounded-xl border border-[var(--brand)]/30 bg-[var(--brand)]/5 px-5 py-4 md:flex-row md:items-center md:justify-between">
        <p className="text-sm md:text-base">{String(live.message ?? "")}</p>
        <Badge variant="outline" className="w-fit border-[var(--brand)]/50 text-[var(--brand)]">
          {chipLabel}
        </Badge>
      </div>
    </Section>
  );
}
