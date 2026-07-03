import { apiRequest } from "@/api/client";
import type { components } from "@/api/types";

export type PaginatedResponse<T> = {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
};

export type ListParams = {
  page?: number;
  page_size?: number;
  search?: string;
  sort_by?: string;
  sort_dir?: "asc" | "desc";
};

export type DashboardStats = components["schemas"]["DashboardStats"];
export type SiteSettingsOut = components["schemas"]["SiteSettingsOut"];

function buildQuery(params: ListParams): string {
  const search = new URLSearchParams();
  if (params.page) search.set("page", String(params.page));
  if (params.page_size) search.set("page_size", String(params.page_size));
  if (params.search) search.set("search", params.search);
  if (params.sort_by) search.set("sort_by", params.sort_by);
  if (params.sort_dir) search.set("sort_dir", params.sort_dir);
  const qs = search.toString();
  return qs ? `?${qs}` : "";
}

export async function listResource<T>(
  path: string,
  params: ListParams = {},
): Promise<PaginatedResponse<T>> {
  return apiRequest<PaginatedResponse<T>>(`${path}${buildQuery(params)}`);
}

export async function getResource<T>(path: string, id: string): Promise<T> {
  return apiRequest<T>(`${path}/${id}`);
}

export async function createResource<T>(path: string, body: unknown): Promise<T> {
  return apiRequest<T>(path, { method: "POST", body });
}

export async function updateResource<T>(path: string, id: string, body: unknown): Promise<T> {
  return apiRequest<T>(`${path}/${id}`, { method: "PATCH", body });
}

export async function deleteResource(path: string, id: string): Promise<void> {
  await apiRequest<void>(`${path}/${id}`, { method: "DELETE" });
}

export async function fetchDashboardStats(): Promise<DashboardStats> {
  return apiRequest<DashboardStats>("/api/admin/dashboard/stats");
}

export async function fetchSiteSettings(): Promise<SiteSettingsOut> {
  return apiRequest<SiteSettingsOut>("/api/admin/site-settings");
}

export async function updateSiteSettings(
  settings: Record<string, unknown>,
): Promise<SiteSettingsOut> {
  return apiRequest<SiteSettingsOut>("/api/admin/site-settings", {
    method: "PATCH",
    body: { settings },
  });
}
