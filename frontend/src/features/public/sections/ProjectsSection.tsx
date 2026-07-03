import { ExternalLink, Github, Star } from "lucide-react";
import { Link } from "react-router";

import { Section } from "@/features/public/components/Section";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardFooter, CardHeader, CardTitle } from "@/components/ui/card";
import { TiltCard } from "@/components/ui/tilt-card";
import type { components } from "@/api/types";
import { recordPersonaSignal } from "@/lib/persona";
import { gradientFor } from "@/lib/gradient";

type Project = components["schemas"]["PublicProjectOut"];

interface ProjectsSectionProps {
  projects: Project[];
}

export function ProjectsSection({ projects }: ProjectsSectionProps) {
  const featured = projects.filter((p) => p.is_featured).slice(0, 6);
  const display = featured.length > 0 ? featured : projects.slice(0, 6);

  if (display.length === 0) return null;

  return (
    <Section
      id="projects"
      title="Featured Projects"
      subtitle="Production systems, open-source tools, and case studies with depth."
    >
      <div className="grid gap-6 md:grid-cols-2">
        {display.map((project) => (
          <TiltCard key={project.id}>
            <Card className="flex h-full flex-col overflow-hidden border-border/60 bg-card p-0">
              <div
                className="flex h-40 items-end p-5"
                style={{ backgroundImage: gradientFor(project.slug ?? project.name) }}
              >
                <CardTitle className="text-2xl font-semibold text-white drop-shadow-sm">
                  {project.name}
                </CardTitle>
              </div>
              <CardHeader className="pb-0">
                <p className="text-sm text-muted-foreground">{project.summary}</p>
              </CardHeader>
              <CardContent className="flex flex-wrap gap-2">
                {(project.stack ?? []).map((tech) => (
                  <Badge key={tech} variant="secondary">
                    {tech}
                  </Badge>
                ))}
              </CardContent>
              <CardFooter className="mt-auto flex flex-wrap gap-2">
                <Button
                  variant="default"
                  size="sm"
                  asChild
                  className="rounded-full bg-ink text-ink-foreground hover:bg-ink/90"
                >
                  <Link
                    to={`/projects/${project.slug}`}
                    onClick={() => recordPersonaSignal("case_study_click")}
                  >
                    Case study
                  </Link>
                </Button>
                {project.github_url ? (
                  <Button variant="outline" size="sm" asChild className="rounded-full">
                    <a href={project.github_url} target="_blank" rel="noreferrer">
                      <Github className="size-4" />
                      Repo
                    </a>
                  </Button>
                ) : null}
                {project.demo_url && project.demo_healthy !== false ? (
                  <Button variant="outline" size="sm" asChild className="rounded-full">
                    <a href={project.demo_url} target="_blank" rel="noreferrer">
                      <ExternalLink className="size-4" />
                      Live demo
                    </a>
                  </Button>
                ) : null}
                {project.stars ? (
                  <span className="ml-auto inline-flex items-center gap-1 text-xs text-muted-foreground">
                    <Star className="size-3" />
                    {project.stars}
                  </span>
                ) : null}
              </CardFooter>
            </Card>
          </TiltCard>
        ))}
      </div>
    </Section>
  );
}
