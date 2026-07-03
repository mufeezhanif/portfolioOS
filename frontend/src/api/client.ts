export interface ApiErrorBody {
  error: {
    code: string;
    message: string;
    details?: unknown;
  };
}

export class ApiError extends Error {
  readonly status: number;
  readonly code: string;

  constructor(status: number, body: ApiErrorBody) {
    super(body.error.message);
    this.name = "ApiError";
    this.status = status;
    this.code = body.error.code;
  }
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
}

const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

let accessToken: string | null = null;
let refreshPromise: Promise<string | null> | null = null;

export function getAccessToken(): string | null {
  return accessToken;
}

export function setAccessToken(token: string | null): void {
  accessToken = token;
}

export function clearAccessToken(): void {
  accessToken = null;
}

async function parseResponse<T>(response: Response): Promise<T> {
  const text = await response.text();
  const data = text ? (JSON.parse(text) as T | ApiErrorBody) : ({} as T);

  if (!response.ok) {
    const body = data as ApiErrorBody;
    if (body && typeof body === "object" && "error" in body) {
      throw new ApiError(response.status, body);
    }
    throw new ApiError(response.status, {
      error: { code: "unknown_error", message: response.statusText || "Request failed" },
    });
  }

  return data as T;
}

async function refreshAccessToken(): Promise<string | null> {
  const response = await fetch(`${API_URL}/api/auth/refresh`, {
    method: "POST",
    credentials: "include",
    headers: { Accept: "application/json" },
  });

  if (!response.ok) {
    clearAccessToken();
    return null;
  }

  const data = await parseResponse<LoginResponse>(response);
  setAccessToken(data.access_token);
  return data.access_token;
}

async function ensureRefreshed(): Promise<string | null> {
  if (!refreshPromise) {
    refreshPromise = refreshAccessToken().finally(() => {
      refreshPromise = null;
    });
  }
  return refreshPromise;
}

export interface RequestOptions extends Omit<RequestInit, "body"> {
  body?: unknown;
  skipAuth?: boolean;
}

export async function apiRequest<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const { body, skipAuth = false, headers: initHeaders, ...rest } = options;

  const headers = new Headers(initHeaders);
  if (body !== undefined && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }
  headers.set("Accept", "application/json");

  if (!skipAuth && accessToken) {
    headers.set("Authorization", `Bearer ${accessToken}`);
  }

  const doFetch = () =>
    fetch(`${API_URL}${path}`, {
      ...rest,
      headers,
      credentials: "include",
      body: body !== undefined ? JSON.stringify(body) : undefined,
    });

  let response = await doFetch();

  if (response.status === 401 && !skipAuth && path !== "/api/auth/refresh") {
    const newToken = await ensureRefreshed();
    if (newToken) {
      headers.set("Authorization", `Bearer ${newToken}`);
      response = await doFetch();
    }
  }

  return parseResponse<T>(response);
}

export async function login(password: string): Promise<LoginResponse> {
  const data = await apiRequest<LoginResponse>("/api/auth/login", {
    method: "POST",
    body: { password },
    skipAuth: true,
  });
  setAccessToken(data.access_token);
  return data;
}

export async function logout(): Promise<void> {
  try {
    await apiRequest("/api/auth/logout", { method: "POST" });
  } finally {
    clearAccessToken();
  }
}

export async function fetchMe(): Promise<{ sub: string; role: string }> {
  return apiRequest("/api/auth/me");
}
