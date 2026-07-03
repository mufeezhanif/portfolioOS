import { Link } from "react-router";

import { MetaTags } from "@/features/public/components/MetaTags";
import { Button } from "@/components/ui/button";

export function NotFoundPage() {
  return (
    <>
      <MetaTags title="Page not found" />
      <div className="flex min-h-[50vh] flex-col items-center justify-center gap-4 py-24 text-center">
        <p className="text-6xl font-bold text-muted-foreground">404</p>
        <h1 className="text-xl font-medium">This page doesn&apos;t exist.</h1>
        <Button asChild className="bg-[var(--brand)] hover:bg-[var(--brand)]/90">
          <Link to="/">Back home</Link>
        </Button>
      </div>
    </>
  );
}
