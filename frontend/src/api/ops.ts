import { apiRequest } from "@/api/client";

export interface BudgetStatus {
  monthly_spend_usd: number;
  budget_usd: number;
  percent_used: number;
  level: "ok" | "warning" | "degraded";
  degraded: boolean;
}

export interface AnalyticsSummary {
  visitors_per_day: { date: string; count: number }[];
  top_pages: { path: string; count: number }[];
  click_counts: Record<string, number>;
  persona_breakdown: Record<string, number>;
  section_funnel: { section: string; views: number }[];
  avg_time_on_page_ms: number;
  days: number;
}

export interface LeadRecord {
  id: string;
  name: string | null;
  email: string;
  message: string | null;
  company: string | null;
  company_meta: Record<string, unknown> | null;
  persona: string | null;
  stage: string;
  source: string | null;
  is_hot: boolean;
  is_warm: boolean;
  notes: string | null;
  next_action: string | null;
  conversation_id: string | null;
  created_at: string;
  updated_at: string;
}

export interface GapCluster {
  id: string;
  representative_question: string;
  questions: string[];
  occurrence_count: number;
  status: string;
  draft_faq_answer: string | null;
  project_id: string | null;
}

export async function fetchBudgetStatus(): Promise<BudgetStatus> {
  return apiRequest<BudgetStatus>("/api/admin/ops/budget");
}

export async function fetchAnalytics(days = 30): Promise<AnalyticsSummary> {
  return apiRequest<AnalyticsSummary>(`/api/admin/analytics?days=${days}`);
}

export async function fetchObservability(days = 30): Promise<Record<string, unknown>> {
  return apiRequest(`/api/admin/observability?days=${days}`);
}

export async function fetchLeads(): Promise<LeadRecord[]> {
  return apiRequest<LeadRecord[]>("/api/admin/leads");
}

export async function updateLead(
  id: string,
  body: Partial<{ stage: string; notes: string; next_action: string }>,
): Promise<void> {
  await apiRequest(`/api/admin/leads/${id}`, { method: "PATCH", body });
}

export async function draftLeadFollowup(id: string): Promise<{ draft: string }> {
  return apiRequest(`/api/admin/leads/${id}/draft-followup`, { method: "POST" });
}

export async function fetchGaps(): Promise<GapCluster[]> {
  return apiRequest<GapCluster[]>("/api/admin/gaps");
}

export async function draftGapFaq(id: string): Promise<{ draft_faq_answer: string }> {
  return apiRequest(`/api/admin/gaps/${id}/draft-faq`, { method: "POST" });
}

export async function approveGapFaq(id: string, draft?: string): Promise<void> {
  await apiRequest(`/api/admin/gaps/${id}/approve`, {
    method: "POST",
    body: { draft_faq_answer: draft },
  });
}

export async function runGapMiner(): Promise<{ clusters_created: number }> {
  return apiRequest("/api/admin/gaps/run-miner", { method: "POST" });
}

export async function fetchSystemStatus(): Promise<Record<string, unknown>> {
  return apiRequest("/api/public/system", { skipAuth: true });
}

export async function fetchPublicStats(): Promise<Record<string, unknown>> {
  return apiRequest("/api/public/stats", { skipAuth: true });
}
