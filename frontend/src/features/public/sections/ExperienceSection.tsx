import { Section } from "@/features/public/components/Section";
import type { components } from "@/api/types";

type Experience = components["schemas"]["ExperienceOut"];

interface ExperienceSectionProps {
  experiences: Experience[];
}

export function ExperienceSection({ experiences }: ExperienceSectionProps) {
  if (experiences.length === 0) return null;

  const professional = experiences.filter((e) => e.kind !== "leadership");
  const leadership = experiences.filter((e) => e.kind === "leadership");

  const renderTimeline = (items: Experience[], label: string) =>
    items.length > 0 ? (
      <div className="flex flex-col gap-6">
        <h3 className="text-sm font-medium uppercase tracking-wider text-muted-foreground">
          {label}
        </h3>
        <div className="relative flex flex-col gap-8 border-l border-border pl-6">
          {items.map((exp) => (
            <div key={exp.id} className="relative">
              <span className="absolute -left-[1.6rem] top-1.5 size-2.5 rounded-full bg-[var(--brand)]" />
              <div className="flex flex-col gap-1">
                <p className="font-medium">{exp.role}</p>
                <p className="text-sm text-muted-foreground">
                  {exp.org} · {exp.start_date}
                  {exp.end_date ? ` – ${exp.end_date}` : " – Present"}
                </p>
              </div>
              {(exp.bullets ?? []).length > 0 ? (
                <ul className="mt-3 list-disc space-y-1 pl-4 text-sm text-muted-foreground">
                  {(exp.bullets ?? []).map((bullet) => (
                    <li key={bullet}>{bullet}</li>
                  ))}
                </ul>
              ) : null}
            </div>
          ))}
        </div>
      </div>
    ) : null;

  return (
    <Section id="experience" title="Experience" subtitle="Roles, impact, and leadership.">
      <div className="grid gap-12 lg:grid-cols-2">
        {renderTimeline(professional, "Professional")}
        {renderTimeline(leadership, "Leadership")}
      </div>
    </Section>
  );
}
