import { useQuery } from "@tanstack/react-query";
import { lazy, Suspense } from "react";

import { fetchPublicConfig, fetchPublicSite, fetchWritingFeed } from "@/api/public";
import { MetaTags } from "@/features/public/components/MetaTags";
import { AchievementsSection } from "@/features/public/sections/AchievementsSection";
import { ContactSection } from "@/features/public/sections/ContactSection";
import { ExperienceSection } from "@/features/public/sections/ExperienceSection";
import { FaqSection } from "@/features/public/sections/FaqSection";
import { HeroSection } from "@/features/public/sections/HeroSection";
import { LiveStatusSection } from "@/features/public/sections/LiveStatusSection";
import { ProjectsSection } from "@/features/public/sections/ProjectsSection";
import { ServicesSection } from "@/features/public/sections/ServicesSection";
import { SkillsSection } from "@/features/public/sections/SkillsSection";
import { SocialProofSection } from "@/features/public/sections/SocialProofSection";

const WritingSection = lazy(() =>
  import("@/features/public/sections/WritingSection").then((m) => ({ default: m.WritingSection })),
);

export function HomePage() {
  const {
    data: site,
    isLoading,
    isError,
  } = useQuery({
    queryKey: ["public", "site"],
    queryFn: fetchPublicSite,
  });

  const { data: config } = useQuery({
    queryKey: ["public", "config"],
    queryFn: fetchPublicConfig,
  });

  const { data: writing } = useQuery({
    queryKey: ["public", "writing"],
    queryFn: fetchWritingFeed,
  });

  if (isLoading) {
    return <p className="py-24 text-center text-muted-foreground">Loading…</p>;
  }

  if (isError || !site) {
    return (
      <p className="py-24 text-center text-destructive">
        Could not load site content. Is the API running?
      </p>
    );
  }

  const hero = (site.settings?.hero ?? {}) as Record<string, string>;
  const siteName = config?.site_name ?? hero.headline ?? "Portfolio";
  const settings = (site.settings ?? {}) as Record<string, unknown>;

  return (
    <>
      <MetaTags
        title={`${siteName} — Backend Engineer`}
        description={hero.subheadline}
        domain={config?.domain}
      />
      <HeroSection settings={settings} />
      <LiveStatusSection settings={settings} />
      <ServicesSection services={site.services ?? []} />
      <FaqSection faqs={site.faqs ?? []} />
      <ProjectsSection projects={site.projects ?? []} />
      <SkillsSection skills={site.skills ?? []} />
      <ExperienceSection experiences={site.experiences ?? []} />
      <AchievementsSection achievements={site.achievements ?? []} />
      <SocialProofSection settings={settings} projects={site.projects ?? []} />
      <Suspense fallback={<div className="py-16" />}>
        <WritingSection articles={writing ?? []} />
      </Suspense>
      <ContactSection settings={settings} />
    </>
  );
}
