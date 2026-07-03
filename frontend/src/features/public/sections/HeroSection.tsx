import { motion, useReducedMotion } from "framer-motion";
import { Github, Linkedin } from "lucide-react";
import { useMemo } from "react";

import { Section } from "@/features/public/components/Section";
import { detectPersona, getHeroCta, recordPersonaSignal } from "@/lib/persona";
import { trackClick } from "@/lib/analytics";
import { Button } from "@/components/ui/button";
import { Magnetic } from "@/components/ui/magnetic-button";
import { TextReveal } from "@/components/ui/text-reveal";

interface HeroSectionProps {
  settings: Record<string, unknown>;
}

export function HeroSection({ settings }: HeroSectionProps) {
  const reduceMotion = useReducedMotion();
  const persona = useMemo(() => detectPersona(), []);
  const cta = useMemo(() => getHeroCta(persona, settings), [persona, settings]);
  const hero = (settings.hero ?? {}) as Record<string, string>;
  const social = (settings.social ?? {}) as Record<string, string>;
  const about = (settings.about ?? {}) as Record<string, string>;
  const year = new Date().getFullYear();

  return (
    <Section id="hero" className="relative pb-16 pt-16 md:pt-24">
      <div className="grid gap-10 lg:grid-cols-[1fr_320px]">
        <motion.div
          initial={reduceMotion ? false : { opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
          className="flex flex-col gap-3"
        >
          <div className="flex items-baseline gap-3 text-xs font-medium uppercase tracking-widest text-muted-foreground">
            <span>©{year}</span>
            <span aria-hidden>/</span>
            <span>Creating since 2020</span>
          </div>
          <h1 className="text-5xl font-bold uppercase leading-[0.95] tracking-tight md:text-7xl lg:text-8xl">
            <TextReveal text={hero.headline ?? "Software Engineer"} />
          </h1>
        </motion.div>

        <motion.div
          initial={reduceMotion ? false : { opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.5, delay: 0.2 }}
          className="hidden aspect-square w-full max-w-[200px] justify-self-end overflow-hidden rounded-2xl bg-ink lg:flex"
        >
          {hero.avatar_url ? (
            <img src={hero.avatar_url} alt="" className="size-full object-cover" />
          ) : null}
        </motion.div>
      </div>

      <div className="mt-10 grid gap-8 border-t border-border pt-10 lg:grid-cols-2">
        <div className="flex flex-col gap-4">
          <p className="text-base leading-relaxed text-muted-foreground">
            {hero.subheadline ?? about.body?.split("\n")[0]}
          </p>
          <Magnetic className="self-start">
            <Button
              asChild
              size="lg"
              className="rounded-full bg-ink px-6 text-ink-foreground hover:bg-ink/90"
            >
              <a
                href={cta.primary.href}
                onClick={() => {
                  if (cta.primary.href.includes("resume")) recordPersonaSignal("resume_click");
                }}
              >
                {cta.primary.label}
              </a>
            </Button>
          </Magnetic>
          <div className="flex gap-4 pt-2">
            {social.github ? (
              <a
                href={social.github}
                className="text-muted-foreground transition-colors hover:text-foreground"
                aria-label="GitHub"
                onClick={() => trackClick("github", "hero")}
              >
                <Github className="size-5" />
              </a>
            ) : null}
            {social.linkedin ? (
              <a
                href={social.linkedin}
                className="text-muted-foreground transition-colors hover:text-foreground"
                aria-label="LinkedIn"
              >
                <Linkedin className="size-5" />
              </a>
            ) : null}
          </div>
        </div>

        <p className="text-2xl font-medium leading-snug tracking-tight text-muted-foreground/70 md:text-3xl">
          From idea to launch. Clean, scalable systems built to move fast, stay simple, and
          perform in real-world use — driven by clarity, structured engineering, and intentional
          design.
          {cta.secondary ? (
            <Button variant="link" asChild className="ml-2 px-0 text-foreground underline">
              <a href={cta.secondary.href}>{cta.secondary.label}</a>
            </Button>
          ) : null}
        </p>
      </div>
    </Section>
  );
}
