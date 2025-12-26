/**
 * Entity Types
 * These represent the core data models of Trackwise
 */

export interface BaseEntity {
  id: string;
  createdAt: string;
  updatedAt: string;
}

// Case Types
export enum CaseType {
  BILL = 'BILL',
  RENEWAL = 'RENEWAL',
  RETURN = 'RETURN',
  DISPUTE = 'DISPUTE',
  APPOINTMENT = 'APPOINTMENT',
  WARRANTY = 'WARRANTY',
  OTHER = 'OTHER',
}

export enum CaseStatus {
  OPEN = 'OPEN',
  IN_PROGRESS = 'IN_PROGRESS',
  WAITING = 'WAITING',
  DONE = 'DONE',
  CANCELED = 'CANCELED',
}

export enum Priority {
  LOW = 'LOW',
  MEDIUM = 'MEDIUM',
  HIGH = 'HIGH',
}

export interface Case {
  id: string;
  userId: string;
  title: string;
  type: CaseType;
  status: CaseStatus;
  priority: Priority;
  merchantName?: string;
  externalRefs?: Record<string, any>;
  metadata?: Record<string, any>;
  createdAt: string;
  updatedAt: string;
}

// Task Types
export enum TaskStatus {
  TODO = 'TODO',
  DOING = 'DOING',
  DONE = 'DONE',
  BLOCKED = 'BLOCKED',
}

export interface Task {
  id: string;
  caseId: string;
  title: string;
  status: TaskStatus;
  dueAt?: string;
  payload?: Record<string, any>;
  createdAt: string;
  updatedAt: string;
}

// Case State Types
export enum StateStatus {
  ACTIVE = 'ACTIVE',
  COMPLETED = 'COMPLETED',
  FAILED = 'FAILED',
}

export interface CaseState {
  id: string;
  caseId: string;
  stateKey: string;
  stateStatus: StateStatus;
  startedAt: string;
  endedAt?: string;
  notes?: string;
}

// Event Types
export enum EventKind {
  CREATED = 'CREATED',
  UPDATED = 'UPDATED',
  EMAIL_IMPORTED = 'EMAIL_IMPORTED',
  DOC_IMPORTED = 'DOC_IMPORTED',
  TASK_CREATED = 'TASK_CREATED',
  STATE_CHANGED = 'STATE_CHANGED',
  REMINDER_SENT = 'REMINDER_SENT',
}

export interface Event {
  id: string;
  caseId: string;
  kind: EventKind;
  message: string;
  data?: Record<string, any>;
  createdAt: string;
}

// Timeline Types
export interface TimelineItem {
  type: 'event' | 'task' | 'state';
  data: Event | Task | CaseState;
  timestamp: string;
}

export interface Timeline {
  items: TimelineItem[];
  total: number;
}

// User Types
export interface User extends BaseEntity {
  email: string;
  name: string;
  avatarUrl?: string;
}

