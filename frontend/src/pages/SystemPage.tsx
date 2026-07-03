import { useQuery } from "@tanstack/react-query";

import { fetchSystemStatus } from "@/api/ops";
import { MetaTags } from "@/features/public/components/MetaTags";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

export function SystemPage() {
  const { data, isLoading } = useQuery({
    queryKey: ["public", "system"],
    queryFn: fetchSystemStatus,
  });

  return (
    <>
      <MetaTags title="System Status" path="/system" />
      <div className="flex flex-col gap-8 py-12">
        <header>
          <h1 className="text-3xl font-bold tracking-tight">This site is a system.</h1>
          <p className="mt-2 text-muted-foreground">Live infrastructure numbers — no PII.</p>
        </header>

        <Card className="border-border/60">
          <CardHeader>
            <CardTitle>Architecture</CardTitle>
          </CardHeader>
          <CardContent>
            <svg viewBox="0 0 400 120" className="w-full max-w-lg text-muted-foreground" aria-hidden>
              <rect x="10" y="40" width="80" height="40" rx="4" fill="none" stroke="currentColor" />
              <text x="50" y="65" textAnchor="middle" fontSize="10" fill="currentColor">
                Vercel SPA
              </text>
              <rect x="150" y="40" width="80" height="40" rx="4" fill="none" stroke="currentColor" />
              <text x="190" y="65" textAnchor="middle" fontSize="10" fill="currentColor">
                FastAPI
              </text>
              <rect x="290" y="40" width="80" height="40" rx="4" fill="none" stroke="currentColor" />
              <text x="330" y="65" textAnchor="middle" fontSize="10" fill="currentColor">
                Neon + pgvector
              </text>
              <line x1="90" y1="60" x2="150" y2="60" stroke="currentColor" />
              <line x1="230" y1="60" x2="290" y2="60" stroke="currentColor" />
            </svg>
          </CardContent>
        </Card>

        {isLoading ? (
          <p className="text-muted-foreground">Loading…</p>
        ) : (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {Object.entries(data ?? {}).map(([key, value]) => (
              <Card key={key}>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-normal text-muted-foreground">{key}</CardTitle>
                  <p className="text-2xl font-semibold">{String(value)}</p>
                </CardHeader>
              </Card>
            ))}
          </div>
        )}
      </div>
    </>
  );
}
