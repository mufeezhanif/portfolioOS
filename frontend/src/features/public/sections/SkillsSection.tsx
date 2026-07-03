import { motion } from "framer-motion";
import { useState } from "react";

import { Section } from "@/features/public/components/Section";
import type { components } from "@/api/types";

type Skill = components["schemas"]["PublicSkillOut"];

interface SkillsSectionProps {
  skills: Skill[];
}

const CATEGORY_LABELS: Record<string, string> = {
  backend: "Backend",
  frontend: "Frontend",
  data: "Data",
  ml: "Machine Learning",
  devops: "DevOps",
  other: "Other",
};

const CATEGORY_DOT: Record<string, string> = {
  backend: "bg-emerald-400",
  frontend: "bg-sky-400",
  data: "bg-amber-400",
  ml: "bg-fuchsia-400",
  devops: "bg-orange-400",
  other: "bg-zinc-400",
};

export function SkillsSection({ skills }: SkillsSectionProps) {
  const [activeSkill, setActiveSkill] = useState<Skill | null>(null);

  if (skills.length === 0) return null;

  const grouped = skills.reduce<Record<string, Skill[]>>((acc, skill) => {
    const cat = skill.category ?? "other";
    acc[cat] = acc[cat] ?? [];
    acc[cat].push(skill);
    return acc;
  }, {});

  return (
    <Section
      id="skills"
      title="Skills"
      subtitle="Evidence-linked — click a skill to see projects, commits, and posts that prove it."
    >
      <div className="flex flex-col gap-8">
        {Object.entries(grouped).map(([category, items]) => (
          <div key={category} className="flex flex-col gap-3">
            <h3 className="text-sm font-medium uppercase tracking-wider text-muted-foreground">
              {CATEGORY_LABELS[category] ?? category}
            </h3>
            <div className="flex flex-wrap gap-2">
              {items.map((skill) => {
                const active = activeSkill?.id === skill.id;
                return (
                  <motion.button
                    key={skill.id}
                    type="button"
                    whileHover={{ scale: 1.06, y: -2 }}
                    whileTap={{ scale: 0.97 }}
                    onClick={() => setActiveSkill(skill)}
                    className={[
                      "inline-flex items-center gap-2 rounded-full border px-3.5 py-1.5 text-sm font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
                      active
                        ? "border-[var(--brand)] bg-[var(--brand)]/15 text-foreground shadow-[0_0_0_1px_var(--brand)_inset]"
                        : "border-border/60 bg-card/40 text-muted-foreground hover:border-[var(--brand)]/50 hover:text-foreground hover:shadow-[0_0_16px_-4px_var(--brand)]",
                    ].join(" ")}
                  >
                    <span
                      className={`size-1.5 rounded-full ${CATEGORY_DOT[category] ?? CATEGORY_DOT.other}`}
                      aria-hidden
                    />
                    {skill.name}
                  </motion.button>
                );
              })}
            </div>
          </div>
        ))}
      </div>

      {activeSkill ? (
        <motion.div
          initial={{ opacity: 0, y: -8, height: 0 }}
          animate={{ opacity: 1, y: 0, height: "auto" }}
          transition={{ duration: 0.25 }}
          className="mt-8 rounded-xl border border-border/60 bg-card/50 p-5"
        >
          <h4 className="mb-3 font-medium">{activeSkill.name} — evidence</h4>
          <ul className="flex flex-col gap-2 text-sm text-muted-foreground">
            {(activeSkill.evidence ?? []).map((ev) => (
              <li key={ev.id}>
                <span className="text-foreground">{ev.ref_label ?? ev.evidence_type}</span>
                {ev.ref_url ? (
                  <>
                    {" — "}
                    <a
                      href={ev.ref_url}
                      className="text-[var(--brand)] hover:underline"
                      target="_blank"
                      rel="noreferrer"
                    >
                      View
                    </a>
                  </>
                ) : null}
              </li>
            ))}
          </ul>
        </motion.div>
      ) : null}
    </Section>
  );
}
