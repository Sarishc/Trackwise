import { Case, Task, CaseState, CaseType, CaseStatus, Priority, TaskStatus } from './entities';

/**
 * API Response Types
 */

export interface ApiResponse<T = any> {
  data?: T;
  error?: string;
  message?: string;
  status: 'success' | 'error';
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  pageSize: number;
  totalPages: number;
}

export interface HealthCheckResponse {
  status: 'ok' | 'error';
  database?: 'connected' | 'disconnected';
  timestamp?: string;
}

/**
 * API Request Types
 */

export interface PaginationParams {
  page?: number;
  pageSize?: number;
  sortBy?: string;
  sortOrder?: 'asc' | 'desc';
}

export interface SearchParams extends PaginationParams {
  query?: string;
  filters?: Record<string, any>;
}

/**
 * Case API Types
 */

export interface CreateCaseRequest {
  title: string;
  type: CaseType;
  priority?: Priority;
  merchantName?: string;
  externalRefs?: Record<string, any>;
  metadata?: Record<string, any>;
}

export interface UpdateCaseRequest {
  title?: string;
  type?: CaseType;
  status?: CaseStatus;
  priority?: Priority;
  merchantName?: string;
  externalRefs?: Record<string, any>;
  metadata?: Record<string, any>;
}

export interface ListCasesParams extends PaginationParams {
  status?: CaseStatus;
  type?: CaseType;
  priority?: Priority;
  search?: string;
}

export type CaseListResponse = PaginatedResponse<Case>;

/**
 * Task API Types
 */

export interface CreateTaskRequest {
  title: string;
  dueAt?: string;
  payload?: Record<string, any>;
}

export interface UpdateTaskRequest {
  title?: string;
  status?: TaskStatus;
  dueAt?: string;
  payload?: Record<string, any>;
}

/**
 * State API Types
 */

export interface CreateStateRequest {
  stateKey: string;
  notes?: string;
}

