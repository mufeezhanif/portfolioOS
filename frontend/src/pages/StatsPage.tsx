import { useQuery } from "@tanstack/react-query";

import { fetchPublicStats } from "@/api/ops";
import { MetaTags } from "@/features/public/components/MetaTags";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

export function StatsPage() {
  const { data, isLoading } = useQuery({
    queryKey: ["public", "stats"],
    queryFn: fetchPublicStats,
    staleTime: 300_000,
  });

  return (
    <>
      <MetaTags title="Transparency Stats" path="/stats" />
      <div className="flex flex-col gap-8 py-12">
        <header>
          <h1 className="text-3xl font-bold tracking-tight">Transparency</h1>
          <p className="mt-2 text-muted-foreground">Public metrics — cached 5 min, no PII ever exposed.</p>
        </header>

        {isLoading ? (
          <p className="text-muted-foreground">Loading…</p>
        ) : (
          <div className="grid gap-4 sm:grid-cols-2">
            <Card>
              <CardHeader>
                <CardTitle>Visitors this month</CardTitle>
                <p className="text-3xl font-bold">{String(data?.visitors_this_month ?? 0)}</p>
              </CardHeader>
            </Card>
            <Card>
              <CardHeader>
                <CardTitle>Chat conversations</CardTitle>
                <p className="text-3xl font-bold">{String(data?.chat_conversations_this_month ?? 0)}</p>
              </CardHeader>
            </Card>
            <Card>
              <CardHeader>
                <CardTitle>LLM spend (USD)</CardTitle>
                <p className="text-3xl font-bold">{String(data?.llm_spend_usd ?? 0)}</p>
              </CardHeader>
            </Card>
            <Card>
              <CardHeader>
                <CardTitle>Infra cost (manual)</CardTitle>
                <p className="text-3xl font-bold">{String(data?.infra_cost_usd_manual ?? 0)}</p>
              </CardHeader>
            </Card>
            <Card className="sm:col-span-2">
              <CardHeader>
                <CardTitle>Top projects</CardTitle>
              </CardHeader>
              <CardContent>
                <ul className="flex flex-col gap-1 text-sm">
                  {((data?.top_projects as { name: string; slug: string }[]) ?? []).map((p) => (
                    <li key={p.slug}>{p.name}</li>
                  ))}
                </ul>
              </CardContent>
            </Card>
          </div>
        )}
      </div>
    </>
  );
}
