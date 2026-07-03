import { apiRequest } from "@/api/client";
import type { components } from "@/api/types";

export type PublicSiteResponse = components["schemas"]["PublicSiteResponse"];
export type PublicConfigResponse = components["schemas"]["PublicConfigResponse"];
export type ProjectDetailResponse = components["schemas"]["ProjectDetailResponse"];
export type PublicBlogPostOut = components["schemas"]["PublicBlogPostOut"];
export type WritingArticle = components["schemas"]["WritingArticle"];

export async function fetchPublicSite(): Promise<PublicSiteResponse> {
  return apiRequest<PublicSiteResponse>("/api/public/site", { skipAuth: true });
}

export async function fetchPublicConfig(): Promise<PublicConfigResponse> {
  return apiRequest<PublicConfigResponse>("/api/public/config", { skipAuth: true });
}

export async function fetchWritingFeed(): Promise<WritingArticle[]> {
  return apiRequest<WritingArticle[]>("/api/public/writing", { skipAuth: true });
}

export async function fetchProject(slug: string): Promise<ProjectDetailResponse> {
  return apiRequest<ProjectDetailResponse>(`/api/public/projects/${slug}`, { skipAuth: true });
}

export async function fetchBlogPosts(): Promise<PublicBlogPostOut[]> {
  return apiRequest<PublicBlogPostOut[]>("/api/public/blog", { skipAuth: true });
}

export async function fetchBlogPost(slug: string): Promise<PublicBlogPostOut> {
  return apiRequest<PublicBlogPostOut>(`/api/public/blog/${slug}`, { skipAuth: true });
}

export interface LeadCreatePayload {
  name: string;
  email: string;
  message: string;
  company?: string;
  budget?: string;
  inquiry_type?: string;
  persona?: string;
  website?: string;
}

export async function submitLead(payload: LeadCreatePayload): Promise<{ status: string }> {
  return apiRequest("/api/public/leads", {
    method: "POST",
    body: payload,
    skipAuth: true,
  });
}
