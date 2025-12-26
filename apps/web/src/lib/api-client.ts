import type {
  Case,
  Task,
  CaseState,
  Timeline,
  CreateCaseRequest,
  UpdateCaseRequest,
  ListCasesParams,
  CaseListResponse,
  CreateTaskRequest,
  UpdateTaskRequest,
  CreateStateRequest,
} from "@trackwise/shared";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function fetchAPI<T>(
  endpoint: string,
  options?: RequestInit
): Promise<T> {
  const url = `${API_URL}${endpoint}`;
  
  const response = await fetch(url, {
    headers: {
      "Content-Type": "application/json",
      ...options?.headers,
    },
    ...options,
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: response.statusText }));
    throw new Error(error.detail || "API request failed");
  }

  return response.json();
}

// Cases API
export const casesAPI = {
  list: async (params?: ListCasesParams): Promise<CaseListResponse> => {
    const searchParams = new URLSearchParams();
    
    if (params?.page) searchParams.set("page", params.page.toString());
    if (params?.pageSize) searchParams.set("page_size", params.pageSize.toString());
    if (params?.status) searchParams.set("status", params.status);
    if (params?.type) searchParams.set("type", params.type);
    if (params?.priority) searchParams.set("priority", params.priority);
    if (params?.search) searchParams.set("search", params.search);
    
    const query = searchParams.toString();
    return fetchAPI<CaseListResponse>(
      `/api/v1/cases${query ? `?${query}` : ""}`
    );
  },

  get: async (id: string): Promise<Case> => {
    return fetchAPI<Case>(`/api/v1/cases/${id}`);
  },

  create: async (data: CreateCaseRequest): Promise<Case> => {
    return fetchAPI<Case>("/api/v1/cases", {
      method: "POST",
      body: JSON.stringify(data),
    });
  },

  update: async (id: string, data: UpdateCaseRequest): Promise<Case> => {
    return fetchAPI<Case>(`/api/v1/cases/${id}`, {
      method: "PATCH",
      body: JSON.stringify(data),
    });
  },

  delete: async (id: string): Promise<void> => {
    return fetchAPI<void>(`/api/v1/cases/${id}`, {
      method: "DELETE",
    });
  },

  getTimeline: async (id: string): Promise<Timeline> => {
    return fetchAPI<Timeline>(`/api/v1/cases/${id}/timeline`);
  },

  createTask: async (caseId: string, data: CreateTaskRequest): Promise<Task> => {
    return fetchAPI<Task>(`/api/v1/cases/${caseId}/tasks`, {
      method: "POST",
      body: JSON.stringify(data),
    });
  },

  createState: async (caseId: string, data: CreateStateRequest): Promise<CaseState> => {
    return fetchAPI<CaseState>(`/api/v1/cases/${caseId}/states`, {
      method: "POST",
      body: JSON.stringify(data),
    });
  },
};

// Tasks API
export const tasksAPI = {
  update: async (id: string, data: UpdateTaskRequest): Promise<Task> => {
    return fetchAPI<Task>(`/api/v1/tasks/${id}`, {
      method: "PATCH",
      body: JSON.stringify(data),
    });
  },

  delete: async (id: string): Promise<void> => {
    return fetchAPI<void>(`/api/v1/tasks/${id}`, {
      method: "DELETE",
    });
  },
};

// OAuth API
export const oauthAPI = {
  startGoogle: async (provider: "gmail" | "calendar" | "google"): Promise<{ authorization_url: string }> => {
    return fetchAPI<{ authorization_url: string }>(`/oauth/google/start?provider=${provider}`);
  },

  listConnections: async (): Promise<{ connections: any[] }> => {
    return fetchAPI<{ connections: any[] }>("/oauth/connections");
  },

  disconnect: async (connectionId: string): Promise<void> => {
    return fetchAPI<void>(`/oauth/connections/${connectionId}`, {
      method: "DELETE",
    });
  },
};

// Artifacts API
export const artifactsAPI = {
  list: async (params?: { kind?: string; page?: number; pageSize?: number }): Promise<any> => {
    const searchParams = new URLSearchParams();
    if (params?.kind) searchParams.set("kind", params.kind);
    if (params?.page) searchParams.set("page", params.page.toString());
    if (params?.pageSize) searchParams.set("page_size", params.pageSize.toString());
    
    const query = searchParams.toString();
    return fetchAPI<any>(`/api/v1/artifacts${query ? `?${query}` : ""}`);
  },

  get: async (id: string): Promise<any> => {
    return fetchAPI<any>(`/api/v1/artifacts/${id}`);
  },

  createCaseFrom: async (artifactId: string, data: any): Promise<any> => {
    return fetchAPI<any>(`/api/v1/artifacts/${artifactId}/create-case`, {
      method: "POST",
      body: JSON.stringify(data),
    });
  },
};

// Sync API
export const syncAPI = {
  triggerGmail: async (): Promise<any> => {
    return fetchAPI<any>("/api/v1/sync/gmail", {
      method: "POST",
    });
  },

  getGmailStatus: async (): Promise<any> => {
    return fetchAPI<any>("/api/v1/sync/gmail/status");
  },
};

