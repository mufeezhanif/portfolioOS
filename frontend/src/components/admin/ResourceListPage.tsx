import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { ArrowDown, ArrowUp, Pencil, Plus, Trash2 } from "lucide-react";
import { useMemo, useState } from "react";
import { toast } from "sonner";

import type { ResourceConfig } from "@/admin/resources";
import { createResource, deleteResource, listResource, updateResource } from "@/api/admin";
import { ApiError } from "@/api/client";
import { ResourceForm } from "@/components/admin/ResourceForm";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";

type Row = Record<string, unknown>;

interface ResourceListPageProps {
  config: ResourceConfig;
}

export function ResourceListPage({ config }: ResourceListPageProps) {
  const queryClient = useQueryClient();
  const [search, setSearch] = useState("");
  const [page, setPage] = useState(1);
  const [sortBy, setSortBy] = useState<string | undefined>();
  const [sortDir, setSortDir] = useState<"asc" | "desc">("asc");
  const [mode, setMode] = useState<"list" | "create" | "edit">("list");
  const [selected, setSelected] = useState<Row | null>(null);

  const queryKey = ["admin", config.slug, page, search, sortBy, sortDir];

  const { data, isLoading, isError } = useQuery({
    queryKey,
    queryFn: () =>
      listResource<Row>(config.apiPath, {
        page,
        page_size: 20,
        search: search || undefined,
        sort_by: sortBy,
        sort_dir: sortDir,
      }),
  });

  const invalidate = () => void queryClient.invalidateQueries({ queryKey: ["admin", config.slug] });

  const createMutation = useMutation({
    mutationFn: (body: Record<string, unknown>) => createResource(config.apiPath, body),
    onSuccess: () => {
      toast.success(`${config.label} created`);
      invalidate();
      setMode("list");
    },
    onError: (err: Error) => toast.error(err instanceof ApiError ? err.message : "Create failed"),
  });

  const updateMutation = useMutation({
    mutationFn: ({ id, body }: { id: string; body: Record<string, unknown> }) =>
      updateResource(config.apiPath, id, body),
    onMutate: async ({ id, body }) => {
      await queryClient.cancelQueries({ queryKey });
      const previous = queryClient.getQueryData(queryKey);
      queryClient.setQueryData(queryKey, (old: typeof data) => {
        if (!old) return old;
        return {
          ...old,
          items: old.items.map((item) => (String(item.id) === id ? { ...item, ...body } : item)),
        };
      });
      return { previous };
    },
    onSuccess: () => {
      toast.success(`${config.label} updated`);
      invalidate();
      setMode("list");
      setSelected(null);
    },
    onError: (err: Error, _vars, context) => {
      if (context?.previous) queryClient.setQueryData(queryKey, context.previous);
      toast.error(err instanceof ApiError ? err.message : "Update failed");
    },
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => deleteResource(config.apiPath, id),
    onSuccess: () => {
      toast.success(`${config.label} deleted`);
      invalidate();
    },
    onError: (err: Error) => toast.error(err instanceof ApiError ? err.message : "Delete failed"),
  });

  const rows = useMemo(() => data?.items ?? [], [data?.items]);

  const toggleSort = (key: string) => {
    if (sortBy === key) {
      setSortDir((d) => (d === "asc" ? "desc" : "asc"));
    } else {
      setSortBy(key);
      setSortDir("asc");
    }
  };

  if (mode === "create") {
    return (
      <Card>
        <CardHeader>
          <CardTitle>New {config.label.slice(0, -1)}</CardTitle>
          <CardDescription>Fill in the fields below and save.</CardDescription>
        </CardHeader>
        <CardContent>
          <ResourceForm
            fields={config.fields}
            defaults={config.createDefaults}
            submitting={createMutation.isPending}
            onCancel={() => setMode("list")}
            onSubmit={async (values) => {
              await createMutation.mutateAsync(values);
            }}
          />
        </CardContent>
      </Card>
    );
  }

  if (mode === "edit" && selected) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Edit {config.label.slice(0, -1)}</CardTitle>
          <CardDescription>ID: {String(selected.id)}</CardDescription>
        </CardHeader>
        <CardContent>
          <ResourceForm
            fields={config.fields}
            initialValues={selected}
            isEdit
            submitting={updateMutation.isPending}
            onCancel={() => {
              setMode("list");
              setSelected(null);
            }}
            onSubmit={async (values) => {
              await updateMutation.mutateAsync({ id: String(selected.id), body: values });
            }}
          />
        </CardContent>
      </Card>
    );
  }

  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">{config.label}</h1>
          <p className="text-sm text-muted-foreground">
            {data?.total ?? 0} total · page {data?.page ?? 1} of {data?.pages ?? 1}
          </p>
        </div>
        <Button onClick={() => setMode("create")}>
          <Plus className="size-4" />
          New
        </Button>
      </div>

      <div className="flex gap-2">
        <Input
          placeholder="Search…"
          value={search}
          onChange={(e) => {
            setSearch(e.target.value);
            setPage(1);
          }}
          className="max-w-sm"
        />
      </div>

      <Card>
        <CardContent className="p-0">
          {isLoading ? (
            <p className="p-6 text-sm text-muted-foreground">Loading…</p>
          ) : isError ? (
            <p className="p-6 text-sm text-destructive">
              Failed to load {config.label.toLowerCase()}.
            </p>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  {config.columns.map((col) => (
                    <TableHead key={col.key}>
                      {col.sortable ? (
                        <button
                          type="button"
                          className="inline-flex items-center gap-1 hover:text-foreground"
                          onClick={() => toggleSort(col.key)}
                        >
                          {col.label}
                          {sortBy === col.key ? (
                            sortDir === "asc" ? (
                              <ArrowUp className="size-3" />
                            ) : (
                              <ArrowDown className="size-3" />
                            )
                          ) : null}
                        </button>
                      ) : (
                        col.label
                      )}
                    </TableHead>
                  ))}
                  <TableHead className="w-[120px]">Actions</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {rows.length === 0 ? (
                  <TableRow>
                    <TableCell
                      colSpan={config.columns.length + 1}
                      className="text-muted-foreground"
                    >
                      No items found.
                    </TableCell>
                  </TableRow>
                ) : (
                  rows.map((row) => (
                    <TableRow key={String(row.id)}>
                      {config.columns.map((col) => {
                        const raw = row[col.key];
                        const text = col.render
                          ? col.render(raw, row)
                          : raw === null || raw === undefined
                            ? "—"
                            : String(raw);
                        return <TableCell key={col.key}>{text}</TableCell>;
                      })}
                      <TableCell>
                        <div className="flex gap-1">
                          <Button
                            variant="ghost"
                            size="icon"
                            onClick={() => {
                              setSelected(row);
                              setMode("edit");
                            }}
                          >
                            <Pencil className="size-4" />
                          </Button>
                          <Button
                            variant="ghost"
                            size="icon"
                            onClick={() => {
                              if (confirm("Delete this item?")) {
                                void deleteMutation.mutateAsync(String(row.id));
                              }
                            }}
                          >
                            <Trash2 className="size-4" />
                          </Button>
                        </div>
                      </TableCell>
                    </TableRow>
                  ))
                )}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>

      {data && data.pages > 1 ? (
        <div className="flex items-center justify-end gap-2">
          <Button
            variant="outline"
            size="sm"
            disabled={page <= 1}
            onClick={() => setPage((p) => p - 1)}
          >
            Previous
          </Button>
          <Button
            variant="outline"
            size="sm"
            disabled={page >= data.pages}
            onClick={() => setPage((p) => p + 1)}
          >
            Next
          </Button>
        </div>
      ) : null}
    </div>
  );
}
