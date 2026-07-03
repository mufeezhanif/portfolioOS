import { motion } from "framer-motion";
import { useEffect, useRef } from "react";

import { trackEvent } from "@/lib/analytics";
import { cn } from "@/lib/utils";

interface SectionProps {
  id: string;
  title?: string;
  subtitle?: string;
  children: React.ReactNode;
  className?: string;
}

const SECTION_ORDER = [
  "status",
  "services",
  "faq",
  "projects",
  "skills",
  "experience",
  "achievements",
  "social-proof",
  "writing",
  "contact",
];

export function Section({ id, title, subtitle, children, className }: SectionProps) {
  const tracked = useRef(false);

  useEffect(() => {
    const el = document.getElementById(id);
    if (!el || tracked.current) return;

    const observer = new IntersectionObserver(
      (entries) => {
        if (entries.some((e) => e.isIntersecting) && !tracked.current) {
          tracked.current = true;
          trackEvent("section_view", { section: id });
          observer.disconnect();
        }
      },
      { threshold: 0.25 },
    );
    observer.observe(el);
    return () => observer.disconnect();
  }, [id]);

  const orderIndex = SECTION_ORDER.indexOf(id);
  const kicker = orderIndex >= 0 ? String(orderIndex + 1).padStart(2, "0") : null;

  const body = (
    <>
      {(title || subtitle) && (
        <header className="mb-10 flex flex-col gap-2">
          {title ? (
            <h2 className="flex items-baseline gap-3 text-2xl font-semibold tracking-tight md:text-3xl">
              {kicker ? (
                <span className="font-mono text-sm font-normal text-[var(--brand)]">{kicker}</span>
              ) : null}
              {title}
            </h2>
          ) : null}
          {subtitle ? <p className="max-w-2xl text-muted-foreground">{subtitle}</p> : null}
        </header>
      )}
      {children}
    </>
  );

  if (id === "hero") {
    return (
      <section id={id} className={cn("scroll-mt-24 py-16 md:py-24", className)}>
        {body}
      </section>
    );
  }

  return (
    <motion.section
      id={id}
      className={cn("scroll-mt-24 py-16 md:py-24", className)}
      initial={{ opacity: 0, y: 24 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, amount: 0.2 }}
      transition={{ duration: 0.5, ease: [0.16, 1, 0.3, 1] }}
    >
      {body}
    </motion.section>
  );
}
