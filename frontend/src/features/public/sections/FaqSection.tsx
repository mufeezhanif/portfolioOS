import { ChevronDown } from "lucide-react";
import { useState } from "react";

import { Section } from "@/features/public/components/Section";
import { MarkdownContent } from "@/features/public/components/MarkdownContent";
import type { components } from "@/api/types";
import { cn } from "@/lib/utils";

type Faq = components["schemas"]["FaqOut"];

interface FaqSectionProps {
  faqs: Faq[];
}

export function FaqSection({ faqs }: FaqSectionProps) {
  const [openId, setOpenId] = useState<string | null>(faqs[0]?.id ?? null);

  if (faqs.length === 0) return null;

  return (
    <Section
      id="faq"
      title="FAQ / How I Work"
      subtitle="Process, communication, and what to expect."
    >
      <div className="flex flex-col gap-2">
        {faqs.map((faq) => {
          const isOpen = openId === faq.id;
          return (
            <div key={faq.id} className="rounded-lg border border-border/60">
              <button
                type="button"
                className="flex w-full items-center justify-between gap-4 px-5 py-4 text-left"
                onClick={() => setOpenId(isOpen ? null : faq.id)}
                aria-expanded={isOpen}
              >
                <span className="font-medium">{faq.question}</span>
                <ChevronDown
                  className={cn("size-4 shrink-0 transition-transform", isOpen && "rotate-180")}
                />
              </button>
              {isOpen ? (
                <div className="border-t border-border/60 px-5 py-4 text-sm text-muted-foreground">
                  <MarkdownContent content={faq.answer_md} />
                </div>
              ) : null}
            </div>
          );
        })}
      </div>
    </Section>
  );
}
