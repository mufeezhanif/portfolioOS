import { motion, useReducedMotion } from "framer-motion";
import { GitCommitHorizontal, Github, Star } from "lucide-react";

import { Section } from "@/features/public/components/Section";
import { fadeUp, motionDuration, motionEase, staggerContainer } from "@/lib/motion";
import { cn } from "@/lib/utils";
import type { components } from "@/api/types";

type Project = components["schemas"]["PublicProjectOut"];

interface Testimonial {
  quote: string;
  author: string;
  role?: string;
  company?: string;
  context?: string;
  avatar_url?: string;
}

interface SocialProofSectionProps {
  settings: Record<string, unknown>;
  projects: Project[];
}

function initials(name: string): string {
  return name
    .split(/\s+/)
    .slice(0, 2)
    .map((part) => part[0]?.toUpperCase() ?? "")
    .join("");
}

function roleLine(t: Testimonial): string {
  if (t.role && t.company) return `${t.role} · ${t.company}`;
  if (t.role) return t.role;
  if (t.company) return t.company;
  return t.context ?? "";
}

export function SocialProofSection({ settings, projects }: SocialProofSectionProps) {
  const reduceMotion = useReducedMotion();
  const socialProof = (settings.social_proof ?? {}) as {
    testimonials?: Testimonial[];
    anchors?: { label: string; value: string }[];
    github_contributions?: string;
  };

  const testimonials = socialProof.testimonials ?? [];
  const anchors = socialProof.anchors ?? [];
  const totalStars = projects.reduce((sum, p) => sum + (p.stars ?? 0), 0);
  const repoCount = projects.filter((p) => p.github_url).length;
  const contributions = socialProof.github_contributions ?? null;

  const hasStats = totalStars > 0 || repoCount > 0 || Boolean(contributions);
  const hasContent = testimonials.length > 0 || anchors.length > 0 || hasStats;

  if (!hasContent) return null;

  const useCarousel = testimonials.length >= 5;

  return (
    <Section
      id="social-proof"
      title="Trusted by collaborators"
      subtitle="What people say — and where the work lives in the open."
    >
      {hasStats ? (
        <motion.div
          className="mb-10 flex flex-wrap gap-3"
          initial={reduceMotion ? false : "hidden"}
          whileInView="visible"
          viewport={{ once: true, margin: "-40px" }}
          variants={staggerContainer}
        >
          {totalStars > 0 ? (
            <motion.div
              variants={fadeUp}
              transition={{ duration: motionDuration.normal, ease: motionEase }}
              className="inline-flex items-center gap-2 rounded-full border border-[var(--brand)]/30 bg-[var(--brand)]/10 px-4 py-2"
            >
              <Star className="size-4 text-[var(--brand)]" aria-hidden />
              <span className="text-sm font-semibold">{totalStars.toLocaleString()}</span>
              <span className="text-xs text-muted-foreground">GitHub stars</span>
            </motion.div>
          ) : null}
          {contributions ? (
            <motion.div
              variants={fadeUp}
              transition={{ duration: motionDuration.normal, ease: motionEase }}
              className="inline-flex items-center gap-2 rounded-full border border-border/60 bg-card/50 px-4 py-2"
            >
              <GitCommitHorizontal className="size-4 text-[var(--brand)]" aria-hidden />
              <span className="text-sm font-semibold">{contributions}</span>
              <span className="text-xs text-muted-foreground">contributions</span>
            </motion.div>
          ) : null}
          {repoCount > 0 ? (
            <motion.div
              variants={fadeUp}
              transition={{ duration: motionDuration.normal, ease: motionEase }}
              className="inline-flex items-center gap-2 rounded-full border border-border/60 bg-card/50 px-4 py-2"
            >
              <Github className="size-4 text-[var(--brand)]" aria-hidden />
              <span className="text-sm font-semibold">{repoCount}</span>
              <span className="text-xs text-muted-foreground">public repos</span>
            </motion.div>
          ) : null}
        </motion.div>
      ) : null}

      <div className="grid gap-8 lg:grid-cols-2">
        {testimonials.length > 0 ? (
          <motion.div
            className={cn(
              "flex flex-col gap-4",
              useCarousel && "lg:col-span-2 lg:grid lg:grid-cols-2",
            )}
            initial={reduceMotion ? false : "hidden"}
            whileInView="visible"
            viewport={{ once: true, margin: "-40px" }}
            variants={staggerContainer}
          >
            {testimonials.map((t) => (
              <motion.figure
                key={`${t.author}-${t.quote.slice(0, 32)}`}
                variants={fadeUp}
                transition={{ duration: motionDuration.normal, ease: motionEase }}
                className="flex flex-col gap-4 rounded-xl bg-ink p-6 text-ink-foreground"
              >
                <blockquote className="text-sm leading-relaxed">&ldquo;{t.quote}&rdquo;</blockquote>
                <figcaption className="flex items-center gap-3">
                  {t.avatar_url ? (
                    <img
                      src={t.avatar_url}
                      alt=""
                      className="size-10 rounded-full object-cover"
                      loading="lazy"
                      width={40}
                      height={40}
                    />
                  ) : (
                    <span
                      className="flex size-10 items-center justify-center rounded-full bg-ink-foreground/15 text-xs font-semibold"
                      aria-hidden
                    >
                      {initials(t.author)}
                    </span>
                  )}
                  <div>
                    <p className="text-sm font-medium">{t.author}</p>
                    {roleLine(t) ? (
                      <p className="text-xs text-ink-foreground/60">{roleLine(t)}</p>
                    ) : null}
                  </div>
                </figcaption>
              </motion.figure>
            ))}
          </motion.div>
        ) : null}

        {anchors.length > 0 ? (
          <motion.div
            className="flex flex-col gap-3"
            initial={reduceMotion ? false : "hidden"}
            whileInView="visible"
            viewport={{ once: true, margin: "-40px" }}
            variants={staggerContainer}
          >
            {anchors.map((anchor) => (
              <motion.div
                key={anchor.label}
                variants={fadeUp}
                transition={{ duration: motionDuration.normal, ease: motionEase }}
                className="flex items-center justify-between rounded-lg border border-border/60 bg-card/30 px-4 py-3 text-sm"
              >
                <span className="text-muted-foreground">{anchor.label}</span>
                <span className="font-medium">{anchor.value}</span>
              </motion.div>
            ))}
          </motion.div>
        ) : null}
      </div>
    </Section>
  );
}
