import { ArrowUpRight } from "lucide-react";

import { Section } from "@/features/public/components/Section";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { WritingArticle } from "@/api/public";

interface WritingSectionProps {
  articles: WritingArticle[];
}

export function WritingSection({ articles }: WritingSectionProps) {
  if (articles.length === 0) return null;

  return (
    <Section id="writing" title="Writing" subtitle="Engineering notes — also on Medium.">
      <div className="grid gap-4 md:grid-cols-2">
        {articles.slice(0, 6).map((article) => (
          <Card key={article.link} className="border-border/60 bg-card/50">
            <CardHeader>
              <CardTitle className="text-lg leading-snug">
                <a
                  href={article.link}
                  target="_blank"
                  rel="noreferrer"
                  className="hover:text-[var(--brand)]"
                >
                  {article.title}
                </a>
              </CardTitle>
              {article.published_at ? (
                <p className="text-xs text-muted-foreground">{article.published_at}</p>
              ) : null}
            </CardHeader>
            <CardContent className="flex flex-col gap-3">
              {article.excerpt ? (
                <p className="text-sm text-muted-foreground line-clamp-3">{article.excerpt}</p>
              ) : null}
              <a
                href={article.link}
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-1 text-sm font-medium text-[var(--brand)] hover:underline"
              >
                Read on Medium
                <ArrowUpRight className="size-4" />
              </a>
            </CardContent>
          </Card>
        ))}
      </div>
    </Section>
  );
}
