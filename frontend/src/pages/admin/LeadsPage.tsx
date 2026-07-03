import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { toast } from "sonner";

import { draftLeadFollowup, fetchLeads, updateLead, type LeadRecord } from "@/api/ops";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Textarea } from "@/components/ui/textarea";
import { cn } from "@/lib/utils";

const STAGES = ["new", "replied", "call_booked", "proposal", "won", "lost"] as const;

export function LeadsPage() {
  const queryClient = useQueryClient();
  const { data: leads = [], isLoading } = useQuery({ queryKey: ["admin", "leads"], queryFn: fetchLeads });
  const [selected, setSelected] = useState<LeadRecord | null>(null);

  const moveMutation = useMutation({
    mutationFn: ({ id, stage }: { id: string; stage: string }) => updateLead(id, { stage }),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["admin", "leads"] });
      toast.success("Stage updated");
    },
  });

  const draftMutation = useMutation({
    mutationFn: (id: string) => draftLeadFollowup(id),
    onSuccess: (data) => {
      toast.success("Follow-up drafted");
      if (selected) setSelected({ ...selected, next_action: data.draft });
      void queryClient.invalidateQueries({ queryKey: ["admin", "leads"] });
    },
  });

  const byStage = STAGES.reduce<Record<string, LeadRecord[]>>((acc, stage) => {
    acc[stage] = leads.filter((l) => l.stage === stage);
    return acc;
  }, {});

  return (
    <div className="flex flex-col gap-6">
      <h1 className="text-2xl font-bold tracking-tight">Lead CRM</h1>
      {isLoading ? <p className="text-muted-foreground">Loading…</p> : null}

      <div className="grid gap-4 overflow-x-auto lg:grid-cols-6">
        {STAGES.map((stage) => (
          <div key={stage} className="flex min-w-[200px] flex-col gap-2">
            <h3 className="text-xs font-medium uppercase tracking-wider text-muted-foreground">
              {stage.replace("_", " ")} ({byStage[stage]?.length ?? 0})
            </h3>
            {(byStage[stage] ?? []).map((lead) => (
              <Card
                key={lead.id}
                className={cn(
                  "cursor-pointer border-border/60",
                  lead.is_hot && "border-orange-500/50",
                  selected?.id === lead.id && "ring-2 ring-[var(--brand)]",
                )}
                onClick={() => setSelected(lead)}
              >
                <CardHeader className="p-3">
                  <CardTitle className="text-sm">{lead.name ?? lead.email}</CardTitle>
                  <p className="text-xs text-muted-foreground line-clamp-2">{lead.message}</p>
                </CardHeader>
              </Card>
            ))}
          </div>
        ))}
      </div>

      {selected ? (
        <Card>
          <CardHeader>
            <CardTitle>{selected.name} — {selected.email}</CardTitle>
          </CardHeader>
          <CardContent className="flex flex-col gap-4">
            <p className="text-sm">{selected.message}</p>
            {selected.company_meta ? (
              <pre className="overflow-auto rounded bg-muted p-3 text-xs">
                {JSON.stringify(selected.company_meta, null, 2)}
              </pre>
            ) : null}
            <div className="flex flex-wrap gap-2">
              {STAGES.map((s) => (
                <Button
                  key={s}
                  size="sm"
                  variant={selected.stage === s ? "default" : "outline"}
                  onClick={() => moveMutation.mutate({ id: selected.id, stage: s })}
                >
                  {s}
                </Button>
              ))}
              <Button size="sm" variant="secondary" onClick={() => draftMutation.mutate(selected.id)}>
                AI draft follow-up
              </Button>
            </div>
            {selected.next_action ? (
              <div className="flex flex-col gap-2">
                <Textarea readOnly value={selected.next_action} rows={4} />
                <Button
                  size="sm"
                  variant="outline"
                  onClick={() => void navigator.clipboard.writeText(selected.next_action ?? "")}
                >
                  Copy to clipboard
                </Button>
              </div>
            ) : null}
          </CardContent>
        </Card>
      ) : null}
    </div>
  );
}
