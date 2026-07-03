import { ExternalLink, Trophy } from "lucide-react";

import { Section } from "@/features/public/components/Section";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { components } from "@/api/types";

type Achievement = components["schemas"]["AchievementOut"];

interface AchievementsSectionProps {
  achievements: Achievement[];
}

export function AchievementsSection({ achievements }: AchievementsSectionProps) {
  if (achievements.length === 0) return null;

  return (
    <Section
      id="achievements"
      title="Hackathons & Achievements"
      subtitle="Competitions, awards, and certifications."
    >
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {achievements.map((item) => (
          <Card key={item.id} className="border-border/60 bg-card/50">
            <CardHeader className="flex flex-row items-start gap-3">
              <Trophy className="mt-0.5 size-5 shrink-0 text-[var(--brand)]" />
              <div>
                <CardTitle className="text-base">{item.title}</CardTitle>
                {item.event ? <p className="text-sm text-muted-foreground">{item.event}</p> : null}
              </div>
            </CardHeader>
            <CardContent className="flex flex-col gap-2 text-sm text-muted-foreground">
              {item.date ? <p>{item.date}</p> : null}
              {item.description ? <p>{item.description}</p> : null}
              {item.link ? (
                <a
                  href={item.link}
                  className="inline-flex items-center gap-1 text-[var(--brand)] hover:underline"
                  target="_blank"
                  rel="noreferrer"
                >
                  Details <ExternalLink className="size-3" />
                </a>
              ) : null}
            </CardContent>
          </Card>
        ))}
      </div>
    </Section>
  );
}
