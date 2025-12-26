# Trackwise Cases System - Implementation Guide

## Overview

Complete implementation of the Cases management system for Trackwise, including database schema, API endpoints, shared types, and frontend UI.

## ✅ What Was Built

### 1. Database Schema (Alembic Migration)

**Migration File:** `apps/api/alembic/versions/001_create_core_tables.py`

#### Tables Created:

**users**
- `id` (UUID, PK)
- `email` (string, unique, indexed)
- `name` (string)
- `avatar_url` (string, nullable)
- `created_at`, `updated_at` (timestamps)

**cases**
- `id` (UUID, PK)
- `user_id` (UUID, FK → users.id)
- `title` (text)
- `type` (enum: BILL, RENEWAL, RETURN, DISPUTE, APPOINTMENT, WARRANTY, OTHER)
- `status` (enum: OPEN, IN_PROGRESS, WAITING, DONE, CANCELED)
- `priority` (enum: LOW, MEDIUM, HIGH)
- `merchant_name` (text, nullable)
- `external_refs` (jsonb)
- `metadata` (jsonb)
- `created_at`, `updated_at` (timestamps)
- Indexes: user_id, type, status

**case_states**
- `id` (UUID, PK)
- `case_id` (UUID, FK → cases.id)
- `state_key` (text)
- `state_status` (enum: ACTIVE, COMPLETED, FAILED)
- `started_at`, `ended_at` (timestamps)
- `notes` (text, nullable)
- Index: case_id

**tasks**
- `id` (UUID, PK)
- `case_id` (UUID, FK → cases.id)
- `title` (text)
- `status` (enum: TODO, DOING, DONE, BLOCKED)
- `due_at` (timestamptz, nullable)
- `payload` (jsonb)
- `created_at`, `updated_at` (timestamps)
- Index: case_id

**events**
- `id` (UUID, PK)
- `case_id` (UUID, FK → cases.id)
- `kind` (enum: CREATED, UPDATED, EMAIL_IMPORTED, DOC_IMPORTED, TASK_CREATED, STATE_CHANGED, REMINDER_SENT)
- `message` (text)
- `data` (jsonb)
- `created_at` (timestamp, indexed)
- Indexes: case_id, kind, created_at

**audit_logs**
- `id` (UUID, PK)
- `user_id` (UUID, FK → users.id)
- `action` (text)
- `target_type` (text)
- `target_id` (UUID, nullable)
- `diff` (jsonb)
- `created_at` (timestamp, indexed)
- `request_id` (text, nullable)
- Indexes: user_id, created_at

### 2. SQLAlchemy Models

**Location:** `apps/api/app/models/`

- `enums.py` - All enum definitions
- `user.py` - User model
- `case.py` - Case model with relationships
- `case_state.py` - CaseState model
- `task.py` - Task model
- `event.py` - Event model
- `audit_log.py` - AuditLog model

All models include proper relationships and cascade delete rules.

### 3. Pydantic Schemas

**Location:** `apps/api/app/schemas/`

- `user.py` - UserCreate, UserResponse
- `case.py` - CaseCreate, CaseUpdate, CaseResponse, CaseListResponse
- `task.py` - TaskCreate, TaskUpdate, TaskResponse
- `case_state.py` - CaseStateCreate, CaseStateResponse
- `event.py` - EventResponse
- `timeline.py` - TimelineItem, TimelineResponse

### 4. API Endpoints

**Location:** `apps/api/app/routes/`

#### Cases API (`/api/v1/cases`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/cases` | Create new case |
| GET | `/cases` | List cases (with pagination & filters) |
| GET | `/cases/{id}` | Get single case |
| PATCH | `/cases/{id}` | Update case |
| DELETE | `/cases/{id}` | Delete case |
| GET | `/cases/{id}/timeline` | Get case timeline |
| POST | `/cases/{id}/tasks` | Create task for case |
| POST | `/cases/{id}/states` | Create state (auto-completes previous) |

#### Tasks API (`/api/v1/tasks`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| PATCH | `/tasks/{id}` | Update task |
| DELETE | `/tasks/{id}` | Delete task |

**Features:**
- ✅ Pagination with page & page_size
- ✅ Filtering by status, type, priority
- ✅ Search by title or merchant name
- ✅ Automatic event creation
- ✅ State management (auto-complete previous ACTIVE states)
- ✅ Optimistic updates support

### 5. Shared TypeScript Types

**Location:** `packages/shared/src/types/`

Updated files:
- `entities.ts` - All entity types (Case, Task, CaseState, Event, Timeline)
- `api.ts` - API request/response types

All types match the backend Pydantic schemas for type safety.

### 6. Frontend (Next.js)

**Location:** `apps/web/src/`

#### API Client
`lib/api-client.ts`
- Fully typed API client
- `casesAPI` - All case operations
- `tasksAPI` - Task operations
- Error handling

#### Pages

**Cases List** - `/dashboard/cases`
- Displays all cases in a table
- Filters by status, type, priority
- Pagination support
- Click to navigate to detail page

**Case Detail** - `/dashboard/cases/[id]`
- Case header with status badge
- **Tasks Panel**
  - List all tasks
  - Click to toggle completion (optimistic updates)
  - Shows due dates
  - Status badges
- **States Panel**
  - Current and past states
  - Visual indication of active state
  - Timeline of state changes
- **Timeline**
  - Combined events, tasks, states
  - Chronological order (newest first)
  - Visual timeline with dots and lines

#### Features Implemented:
- ✅ TanStack Query for data fetching
- ✅ Optimistic updates for task completion
- ✅ Beautiful UI with shadcn/ui components
- ✅ Responsive design
- ✅ Type-safe throughout

### 7. Seed Script

**Location:** `apps/api/seed.py`

Creates:
- 1 demo user (ID: `00000000-0000-0000-0000-000000000001`)
- 3 sample cases:
  1. **Phone bill dispute** (IN_PROGRESS, HIGH priority)
     - Multiple tasks and events
     - Active state: "negotiating"
  2. **Car insurance renewal** (WAITING, MEDIUM priority)
     - Tasks with due dates
     - Active state: "awaiting_quotes"
  3. **Return defective headphones** (OPEN, LOW priority)
     - Return tasks
     - Active state: "initiated"

### 8. Tests

**Location:** `apps/api/tests/test_cases.py`

Basic tests for:
- Health check
- Create case
- List cases with filters
- Get case
- Update case
- Create task
- Get timeline

## 🚀 Running the System

### 1. Run Database Migration

```bash
cd apps/api
source .venv/bin/activate
alembic upgrade head
```

### 2. Seed Demo Data

```bash
cd apps/api
source .venv/bin/activate
python seed.py
```

### 3. Start API

```bash
cd apps/api
source .venv/bin/activate
make dev
# Or: uvicorn app.main:app --reload
```

### 4. Start Web App

```bash
cd apps/web
npm run dev
```

### 5. Run Tests

```bash
cd apps/api
source .venv/bin/activate
pytest tests/test_cases.py -v
```

## 📍 Accessing the System

- **Web App:** http://localhost:3000
- **Cases List:** http://localhost:3000/dashboard/cases
- **API Docs:** http://localhost:8000/docs
- **API Endpoints:** http://localhost:8000/api/v1

## 🎯 Key Features

### Backend
1. **Strict typing** - Pydantic schemas throughout
2. **Automatic events** - Every action creates timeline events
3. **State management** - Auto-completes previous active states
4. **Relationships** - Cascade deletes properly configured
5. **Pagination** - Efficient pagination on all list endpoints
6. **Filtering** - Status, type, priority filters
7. **Search** - Search by title and merchant name

### Frontend
1. **Type-safe API client** - Full TypeScript types
2. **TanStack Query** - Efficient data fetching and caching
3. **Optimistic updates** - Instant UI feedback on task completion
4. **Beautiful UI** - Modern design with shadcn/ui
5. **Responsive** - Works on all screen sizes
6. **Real-time updates** - Query invalidation on mutations

## 📊 Data Flow Example

### Creating a Task:

1. **User clicks "Add Task"** (future feature)
2. **Frontend** → POST `/api/v1/cases/{id}/tasks`
3. **API** creates task in database
4. **API** creates `TASK_CREATED` event
5. **API** returns task
6. **Frontend** invalidates timeline query
7. **Timeline** automatically refetches and updates

### Completing a Task:

1. **User clicks task checkbox**
2. **Frontend** optimistically updates UI
3. **Frontend** → PATCH `/api/v1/tasks/{id}` with `status: "DONE"`
4. **API** updates task
5. **API** creates `UPDATED` event
6. **On success:** Query invalidation confirms update
7. **On error:** UI rolls back to previous state

## 🔧 Customization Points

### Adding New Case Types

1. Add to `app/models/enums.py`:
   ```python
   class CaseType(str, Enum):
       # ... existing types
       NEW_TYPE = "NEW_TYPE"
   ```

2. Update migration to include new type

3. Update `packages/shared/src/types/entities.ts`:
   ```typescript
   export enum CaseType {
       // ... existing types
       NEW_TYPE = 'NEW_TYPE',
   }
   ```

### Adding New Event Kinds

Same process as case types:
1. Update enum in `enums.py`
2. Update TypeScript enum
3. Create events in your API logic

### Adding Custom Filters

1. Add query parameter to `/cases` endpoint
2. Update `ListCasesParams` in shared types
3. Add filter in frontend UI

## 🧪 Testing Strategy

### Unit Tests
- Model validation
- Schema serialization
- Enum values

### Integration Tests
- API endpoints (provided)
- Database operations
- Cascade deletes

### E2E Tests (Future)
- Complete user flows
- Timeline updates
- State transitions

## 📝 API Examples

### Create a Case

```bash
curl -X POST http://localhost:8000/api/v1/cases \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Dispute credit card charge",
    "type": "DISPUTE",
    "priority": "HIGH",
    "merchantName": "Amazon"
  }'
```

### Get Timeline

```bash
curl http://localhost:8000/api/v1/cases/{case_id}/timeline
```

### Update Task Status

```bash
curl -X PATCH http://localhost:8000/api/v1/tasks/{task_id} \
  -H "Content-Type: application/json" \
  -d '{"status": "DONE"}'
```

## 🎨 UI Screenshots Locations

- **Cases List:** `/dashboard/cases` - Table with filters
- **Case Detail:** `/dashboard/cases/[id]` - Full case view with panels
- **Timeline:** Integrated in case detail page

## 🔐 Authentication Note

Currently uses a hardcoded demo user ID (`00000000-0000-0000-0000-000000000001`). In production:

1. Implement JWT authentication
2. Extract user ID from token
3. Replace `get_current_user_id()` helper with real auth dependency

## 🚧 Future Enhancements

1. **Task Creation UI** - Add task form in frontend
2. **State Update UI** - Add state change form
3. **Case Creation Form** - Full case creation flow
4. **File Uploads** - Attach documents to cases
5. **Email Integration** - Import emails as events
6. **Notifications** - Task reminders and updates
7. **Search** - Full-text search across all fields
8. **Analytics** - Case statistics and charts
9. **Export** - Export cases to PDF/CSV
10. **Collaboration** - Assign cases to team members

## 📚 Code Quality

- ✅ Type hints throughout Python code
- ✅ TypeScript strict mode enabled
- ✅ Proper error handling
- ✅ Database indexes on frequently queried columns
- ✅ Cascade deletes configured
- ✅ Input validation with Pydantic
- ✅ API documentation auto-generated

## 🎉 Summary

You now have a fully functional Cases management system with:
- Complete database schema
- RESTful API with pagination and filters
- Beautiful, type-safe frontend
- Seed data for testing
- Basic test coverage
- End-to-end type safety from database to UI

The system is ready for local development and can be extended with additional features as needed!

