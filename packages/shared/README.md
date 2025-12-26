# @trackwise/shared

Shared TypeScript types and utilities for Trackwise monorepo.

## Contents

- **API Types**: Request/response types for API communication
- **Entity Types**: Core data models (Task, Project, User, etc.)
- **Utilities**: Common helper functions

## Usage

### In the Web App

```typescript
import { Task, TaskStatus, ApiResponse } from '@trackwise/shared';

const task: Task = {
  id: '1',
  title: 'My Task',
  status: TaskStatus.TODO,
  priority: TaskPriority.MEDIUM,
  createdAt: new Date().toISOString(),
  updatedAt: new Date().toISOString(),
};
```

### In the API

These types serve as a reference for the Pydantic models in the FastAPI backend.
You can generate OpenAPI clients from the FastAPI schema to keep types in sync.

## Generating OpenAPI Client

To generate a TypeScript client from the FastAPI OpenAPI schema:

```bash
# Start the API server
cd apps/api
make dev

# In another terminal, generate the client
cd packages/shared
npm run generate-client
```

This will fetch the OpenAPI schema from `http://localhost:8000/openapi.json` and generate TypeScript types.

## Type Synchronization

To keep types synchronized between frontend and backend:

1. Define Pydantic models in FastAPI
2. FastAPI auto-generates OpenAPI schema
3. Use `openapi-typescript` or similar tools to generate TS types
4. Store generated types in this package

Example script (add to package.json):

```json
{
  "scripts": {
    "generate-client": "openapi-typescript http://localhost:8000/openapi.json --output src/generated/api.ts"
  }
}
```

