# Cases System - Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Step 1: Run Database Migration

```bash
cd /Users/sarish/Downloads/Projects/Trackwise/apps/api
source .venv/bin/activate
alembic upgrade head
```

Expected output:
```
INFO  [alembic.runtime.migration] Running upgrade  -> 001_create_core_tables, create core tables
```

### Step 2: Seed Demo Data

```bash
python seed.py
```

Expected output:
```
🌱 Seeding Trackwise database...
✓ Created demo user: demo@trackwise.app
✓ Created case: Dispute excessive phone charges
✓ Created case: Renew car insurance policy
✓ Created case: Return defective wireless headphones
✅ Seeding complete!
```

### Step 3: Start the API (if not running)

```bash
make dev
```

Or:
```bash
uvicorn app.main:app --reload
```

The API will be available at http://localhost:8000

### Step 4: Start the Web App (if not running)

In a new terminal:
```bash
cd /Users/sarish/Downloads/Projects/Trackwise/apps/web
npm run dev
```

The web app will be available at http://localhost:3000

### Step 5: View the Cases

Open your browser and navigate to:
- **Home:** http://localhost:3000
- **Dashboard:** http://localhost:3000/dashboard
- **Cases List:** http://localhost:3000/dashboard/cases

You should see 3 demo cases!

## 🎯 What You'll See

### Cases List Page
- 3 sample cases with different statuses
- Filters for status, type, and priority
- Click any case to see details

### Case Detail Page
- **Header:** Case title, status badge, priority
- **Tasks Panel:** Interactive task list with checkboxes
- **States Panel:** Current and past states
- **Timeline:** Chronological view of all events

## 🧪 Quick API Test

Test the API directly:

```bash
# List all cases
curl http://localhost:8000/api/v1/cases | jq

# Get a specific case (replace {id} with actual case ID from above)
curl http://localhost:8000/api/v1/cases/{id} | jq

# Get case timeline
curl http://localhost:8000/api/v1/cases/{id}/timeline | jq
```

Or visit the interactive API docs:
http://localhost:8000/docs

## ✨ Try These Features

1. **Filter Cases**
   - Use the dropdowns on the cases list page
   - Try filtering by status, type, or priority

2. **Complete a Task**
   - Go to a case detail page
   - Click the circle icon next to a task
   - Watch it update instantly (optimistic update!)

3. **View Timeline**
   - Scroll down on any case detail page
   - See all events in chronological order

## 📊 Sample Data

### Demo User
- **Email:** demo@trackwise.app
- **ID:** 00000000-0000-0000-0000-000000000001

### Case 1: Phone Bill Dispute
- **Status:** IN_PROGRESS
- **Priority:** HIGH
- **Tasks:** 3 tasks (1 done, 1 doing, 1 todo)
- **States:** "detected" → "negotiating" (active)

### Case 2: Insurance Renewal
- **Status:** WAITING
- **Priority:** MEDIUM
- **Tasks:** 3 tasks (all with due dates)
- **State:** "awaiting_quotes" (active)

### Case 3: Product Return
- **Status:** OPEN
- **Priority:** LOW
- **Tasks:** 2 tasks
- **State:** "initiated" (active)

## 🔧 Troubleshooting

### Migration Error?
```bash
# Check if database is running
docker ps | grep postgres

# If not, start it
docker-compose -f infra/docker-compose.yml up -d postgres
```

### API Won't Start?
```bash
# Make sure you're in the virtual environment
source .venv/bin/activate

# Check Python version (should be 3.13)
python --version

# Reinstall dependencies if needed
pip install -r requirements.txt
```

### Web App Won't Start?
```bash
# Install dependencies
npm install

# Check for port conflicts
lsof -i :3000
```

### No Cases Showing?
```bash
# Re-run the seed script
cd apps/api
source .venv/bin/activate
python seed.py

# When prompted, choose 'y' to delete and reseed
```

## 🎓 Next Steps

1. **Explore the API Docs**
   - Visit http://localhost:8000/docs
   - Try out different endpoints
   - See the request/response schemas

2. **Check the Code**
   - Backend models: `apps/api/app/models/`
   - API routes: `apps/api/app/routes/`
   - Frontend pages: `apps/web/src/app/dashboard/cases/`
   - Shared types: `packages/shared/src/types/`

3. **Run the Tests**
   ```bash
   cd apps/api
   source .venv/bin/activate
   pytest tests/test_cases.py -v
   ```

4. **Read the Full Implementation Guide**
   - See `CASES_IMPLEMENTATION.md` for complete details
   - Architecture decisions
   - Customization points
   - Future enhancements

## 📝 Quick Reference

### Key Files
- Migration: `apps/api/alembic/versions/001_create_core_tables.py`
- Models: `apps/api/app/models/`
- API Routes: `apps/api/app/routes/cases.py`
- Frontend: `apps/web/src/app/dashboard/cases/`
- Shared Types: `packages/shared/src/types/`

### Key Endpoints
- List cases: `GET /api/v1/cases`
- Get case: `GET /api/v1/cases/{id}`
- Create case: `POST /api/v1/cases`
- Update case: `PATCH /api/v1/cases/{id}`
- Timeline: `GET /api/v1/cases/{id}/timeline`
- Create task: `POST /api/v1/cases/{id}/tasks`
- Update task: `PATCH /api/v1/tasks/{id}`

### Tech Stack
- **Database:** PostgreSQL with SQLAlchemy
- **API:** FastAPI with Pydantic
- **Frontend:** Next.js 14 with TypeScript
- **UI:** Tailwind CSS + shadcn/ui
- **Data Fetching:** TanStack Query

---

**You're all set! 🎉**

The Cases system is now fully functional and ready to use. Check out the demo cases at http://localhost:3000/dashboard/cases!

