import { useQuery } from "@tanstack/react-query";
import { motion, useReducedMotion } from "framer-motion";
import { ArrowLeft, ExternalLink, Github, Star, Target } from "lucide-react";
import { useEffect, useState } from "react";
import { Link, useParams } from "react-router";

import { fetchProject } from "@/api/public";
import { MetaTags } from "@/features/public/components/MetaTags";
import { MarkdownContent, extractHeadings } from "@/features/public/components/MarkdownContent";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { motionDuration, motionEase } from "@/lib/motion";
import { cn } from "@/lib/utils";

interface CaseStudyMeta {
  client?: string;
  impact?: string;
  problem?: string;
}

function buildContextLine(meta: CaseStudyMeta, summary: string | null | undefined): string {
  if (meta.client && meta.impact) {
    return `Built for ${meta.client} — ${meta.impact}`;
  }
  if (meta.impact) return meta.impact;
  if (meta.problem) return meta.problem;
  return summary ?? "";
}

export function ProjectPage() {
  const { slug = "" } = useParams();
  const reduceMotion = useReducedMotion();
  const [progress, setProgress] = useState(0);

  const { data, isLoading, isError } = useQuery({
    queryKey: ["public", "project", slug],
    queryFn: () => fetchProject(slug),
    enabled: Boolean(slug),
  });

  useEffect(() => {
    const onScroll = () => {
      const el = document.documentElement;
      const scrollable = el.scrollHeight - window.innerHeight;
      setProgress(scrollable > 0 ? (window.scrollY / scrollable) * 100 : 0);
    };
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  if (isLoading) return <p className="py-24 text-center text-muted-foreground">Loading…</p>;
  if (isError || !data) {
    return (
      <div className="flex flex-col items-center gap-4 py-24">
        <p className="text-destructive">Project not found.</p>
        <Button variant="outline" asChild>
          <Link to="/">Back home</Link>
        </Button>
      </div>
    );
  }

  const { project, case_study: caseStudy } = data;
  const markdown = caseStudy?.markdown ?? project.description_md ?? "";
  const headings = extractHeadings(markdown);
  const meta = (caseStudy?.structured_json ?? {}) as CaseStudyMeta;
  const contextLine = buildContextLine(meta, project.summary);

  return (
    <>
      <MetaTags
        title={`${project.name} — Case Study`}
        description={contextLine || project.summary || undefined}
        path={`/projects/${project.slug}`}
      />
      <div
        className="fixed inset-x-0 top-0 z-50 h-0.5 bg-[var(--brand)] transition-[width]"
        style={{ width: `${progress}%` }}
        aria-hidden
      />

      <div className="mb-8">
        <Button variant="ghost" size="sm" asChild className="-ml-2">
          <Link to="/#projects">
            <ArrowLeft className="size-4" />
            All projects
          </Link>
        </Button>
      </div>

      <motion.header
        className="mb-10 flex flex-col gap-5"
        initial={reduceMotion ? false : { opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: motionDuration.normal, ease: motionEase }}
      >
        <p className="text-xs font-medium uppercase tracking-widest text-[var(--brand)]">
          Case study
        </p>
        <h1 className="text-3xl font-bold tracking-tight md:text-4xl">{project.name}</h1>

        {contextLine ? (
          <p className="flex items-start gap-2 text-lg text-muted-foreground md:text-xl">
            <Target className="mt-1 size-5 shrink-0 text-[var(--brand)]" aria-hidden />
            <span>{contextLine}</span>
          </p>
        ) : null}

        <div className="flex flex-wrap items-center gap-2">
          {(project.stack ?? []).map((tech) => (
            <Badge key={tech} variant="secondary">
              {tech}
            </Badge>
          ))}
        </div>

        <div className="flex flex-wrap gap-3">
          {project.github_url ? (
            <Button variant="outline" size="sm" asChild>
              <a href={project.github_url} target="_blank" rel="noreferrer">
                <Github className="size-4" />
                Repository
              </a>
            </Button>
          ) : null}
          {project.demo_url && project.demo_healthy !== false ? (
            <Button
              size="sm"
              asChild
              className="bg-[var(--brand)] text-white hover:bg-[var(--brand)]/90"
            >
              <a href={project.demo_url} target="_blank" rel="noreferrer">
                <ExternalLink className="size-4" />
                Live demo
              </a>
            </Button>
          ) : null}
          {project.stars ? (
            <span className="inline-flex items-center gap-1 self-center text-sm text-muted-foreground">
              <Star className="size-4" />
              {project.stars} stars
            </span>
          ) : null}
        </div>
      </motion.header>

      <div className="grid gap-10 lg:grid-cols-[220px_1fr]">
        {headings.length > 0 ? (
          <nav className="hidden lg:block">
            <p className="mb-3 text-xs font-medium uppercase tracking-wider text-muted-foreground">
              On this page
            </p>
            <ul className="sticky top-24 flex flex-col gap-2 text-sm">
              {headings.map((h) => (
                <li key={h.id} className={cn(h.level === 3 && "pl-3")}>
                  <a href={`#${h.id}`} className="text-muted-foreground hover:text-foreground">
                    {h.text}
                  </a>
                </li>
              ))}
            </ul>
          </nav>
        ) : (
          <div />
        )}

        <article>
          {markdown ? (
            <MarkdownContent content={markdown} />
          ) : (
            <p className="text-muted-foreground">
              Full write-up is on the way. In the meantime, explore the repository or live demo
              above.
            </p>
          )}
        </article>
      </div>
    </>
  );
}
