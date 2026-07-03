import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";

import { approveGapFaq, draftGapFaq, fetchGaps, runGapMiner } from "@/api/ops";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

export function ContentGapsPage() {
  const queryClient = useQueryClient();
  const { data: gaps = [], isLoading } = useQuery({ queryKey: ["admin", "gaps"], queryFn: fetchGaps });

  const minerMutation = useMutation({
    mutationFn: runGapMiner,
    onSuccess: (d) => {
      toast.success(`Gap miner ran — ${d.clusters_created} clusters`);
      void queryClient.invalidateQueries({ queryKey: ["admin", "gaps"] });
    },
  });

  const draftMutation = useMutation({
    mutationFn: draftGapFaq,
    onSuccess: () => {
      toast.success("FAQ draft generated");
      void queryClient.invalidateQueries({ queryKey: ["admin", "gaps"] });
    },
  });

  const approveMutation = useMutation({
    mutationFn: ({ id, draft }: { id: string; draft?: string }) => approveGapFaq(id, draft),
    onSuccess: () => {
      toast.success("FAQ approved and ingested into RAG");
      void queryClient.invalidateQueries({ queryKey: ["admin", "gaps"] });
    },
  });

  return (
    <div className="flex flex-col gap-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold tracking-tight">Content Gaps</h1>
        <Button onClick={() => minerMutation.mutate()} disabled={minerMutation.isPending}>
          Run gap miner
        </Button>
      </div>
      <p className="text-sm text-muted-foreground">
        Clustered low-confidence chat questions. Draft FAQ answers to close the self-improvement loop.
      </p>

      {isLoading ? <p>Loading…</p> : null}
      <div className="flex flex-col gap-4">
        {gaps.map((gap) => (
          <Card key={gap.id}>
            <CardHeader>
              <CardTitle className="text-base">
                {gap.occurrence_count}× — {gap.representative_question}
              </CardTitle>
            </CardHeader>
            <CardContent className="flex flex-col gap-3">
              {gap.draft_faq_answer ? (
                <pre className="whitespace-pre-wrap rounded bg-muted p-3 text-sm">{gap.draft_faq_answer}</pre>
              ) : null}
              <div className="flex gap-2">
                <Button size="sm" variant="outline" onClick={() => draftMutation.mutate(gap.id)}>
                  Draft FAQ
                </Button>
                <Button
                  size="sm"
                  onClick={() => approveMutation.mutate({ id: gap.id, draft: gap.draft_faq_answer ?? undefined })}
                >
                  Approve → RAG
                </Button>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}
