import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { toast } from "sonner";

import { fetchSiteSettings, updateSiteSettings } from "@/api/admin";
import { ApiError } from "@/api/client";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Textarea } from "@/components/ui/textarea";

export function SiteSettingsPage() {
  const queryClient = useQueryClient();
  const { data, isLoading } = useQuery({
    queryKey: ["admin", "site-settings"],
    queryFn: fetchSiteSettings,
  });

  const [jsonText, setJsonText] = useState<string | null>(null);

  const displayText = jsonText ?? (data ? JSON.stringify(data.settings, null, 2) : "");

  const saveMutation = useMutation({
    mutationFn: async () => {
      const parsed = JSON.parse(displayText) as Record<string, unknown>;
      return updateSiteSettings(parsed);
    },
    onSuccess: () => {
      toast.success("Site settings saved");
      setJsonText(null);
      void queryClient.invalidateQueries({ queryKey: ["admin", "site-settings"] });
    },
    onError: (err: Error) => {
      if (err instanceof SyntaxError) {
        toast.error("Invalid JSON");
        return;
      }
      toast.error(err instanceof ApiError ? err.message : "Save failed");
    },
  });

  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Site Settings</h1>
        <p className="text-sm text-muted-foreground">
          Hero copy, social links, live status banner, and other site-wide config.
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Settings JSON</CardTitle>
          <CardDescription>
            Single-row document stored in the database. Structured forms arrive in prompt 03.
          </CardDescription>
        </CardHeader>
        <CardContent className="flex flex-col gap-4">
          {isLoading ? (
            <p className="text-sm text-muted-foreground">Loading…</p>
          ) : (
            <>
              <Textarea
                rows={20}
                value={displayText}
                onChange={(e) => setJsonText(e.target.value)}
                className="font-mono text-xs"
              />
              <Button disabled={saveMutation.isPending} onClick={() => void saveMutation.mutate()}>
                {saveMutation.isPending ? "Saving…" : "Save settings"}
              </Button>
            </>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
