# LiftCycle — PLAN.md

> **How to use this file:**
> Start every new Claude Code session with:
> "Claude, continue with PLAN.md"
> Claude Code reads this file, understands current state, and picks up exactly
> where the last session ended.
> Update this file at the END of every session before closing.

---

## Project overview

**LiftCycle** — a multi-user health tracking web app where users track their
menstrual cycle alongside workouts to understand how hormonal phases affect
training performance.

**Stack:** Python 3.12 + FastAPI + SQLModel + PostgreSQL + Alembic (backend)
         React 18 + TypeScript + Vite + Axios (frontend)
**Auth:** HttpOnly cookies (NOT localStorage)
**Hosting:** Railway (backend + DB + frontend)
**Docs:** 01_pdr.md · 02_user_stories.md · 03_tech_spec.md (project root)

---

## Overall progress: 45%

```
[████████████████████░░░░░░░░░░░░░░░░░░░░░░░░] 45%
```

Stages 0, 1 and 2 complete. Backend now has auth, cycles (CRUD + phase
inference), workouts (CRUD + exercises + templates + planning) and exercise
presets (79 seeded). Next: Stage 3 — symptoms, medications, dashboard, insights.

---

## Stage overview

| Stage | Description | Status |
|---|---|---|
| 0 | Reconcile existing backend with tech spec | ✅ COMPLETE |
| 1 | Backend foundation (restructured) | ✅ COMPLETE |
| 2 | Backend domains: cycles, workouts, exercises | ✅ COMPLETE |
| 3 | Backend domains: symptoms, medications, dashboard, insights | 🔄 NEXT |
| 4 | Frontend foundation: router, auth flow, API client | ⏳ PENDING |
| 5 | Frontend pages: dashboard, cycle log, workout log | ⏳ PENDING |
| 6 | Frontend pages: insights, history, settings | ⏳ PENDING |
| 7 | Hosting: Railway deploy, env vars, end-to-end test | ⏳ PENDING |

---

## Detailed checklist

### Stage 0 — Reconciliation ✅ COMPLETE
- [x] Copy updated CLAUDE.md to project root
- [x] Copy 01_pdr.md, 02_user_stories.md, 03_tech_spec.md to project root
- [x] Reconciliation Prompt 1: restructure backend into domain folders
- [x] Reconciliation Prompt 2: UUID PKs, User model fields, UserUpdate schema
- [x] Reconciliation Prompt 3: HttpOnly cookie auth, /refresh, /logout endpoints
- [x] Reconciliation Prompt 4: tests updated for new structure
- [x] All 15 tests green after reconciliation

### Stage 1 — Backend foundation ✅ COMPLETE
- [x] config.py (pydantic-settings, all env vars)
- [x] database.py (engine, session, create_db_and_tables)
- [x] users/models.py (UUID PK, unit_preference, cycle_length_override, last_period_start, updated_at)
- [x] auth/ (router, service, schemas, dependencies — full cookie auth)
- [x] users/ (models, schemas, router stub, service stub)
- [x] cycles/ (models, schemas, service, router — UUID IDs)
- [x] Alembic initialised, first migration created and applied

### Stage 2 — Backend: cycles + workouts + exercises ✅ COMPLETE
- [x] cycles/ phase inference logic added to service.py (exact algorithm from 03_tech_spec.md §5)
- [x] cycles/ missed-period warning surfaced on `POST /cycles` response
- [x] cycles/ `GET /cycles/phase/current` endpoint
- [x] Tests for cycles (25 tests passing: CRUD, phase inference unit tests, current-phase endpoint, missed-period warning, auth)
- [x] workouts/ (models, schemas, service, router — all §6 workout endpoints)
- [x] exercises/ (models, seed.py + seed migration with 79 presets, service, router)
- [x] Tests for workouts + exercises (32 new; 57 total, all green)

### Stage 3 — Backend: remaining domains
- [ ] symptoms/ (models, schemas, service, router)
- [ ] medications/ (models, schemas, service, router)
- [ ] dashboard/ (service assembles month data, router)
- [ ] insights/ (aggregation service, router)
- [ ] Tests for all above

### Stage 4 — Frontend foundation
- [ ] Install date-fns
- [ ] src/api/client.ts (Axios instance, withCredentials, 401 interceptor)
- [ ] src/context/AuthContext.tsx
- [ ] src/types/ (all interfaces mirroring backend schemas)
- [ ] src/App.tsx (router config, protected route wrapper)
- [ ] src/main.tsx (BrowserRouter, AuthContext provider)
- [ ] Page shells: Login, Register, Dashboard, CycleLog, WorkoutLog,
       WorkoutHistory, Insights, Settings
- [ ] src/api/auth.ts + Login and Register pages wired up
- [ ] src/utils/phaseInference.ts (mirrors backend logic exactly)
- [ ] src/utils/unitConversion.ts

### Stage 5 — Frontend: core pages
- [ ] Dashboard page (calendar, today card, recent workouts)
- [ ] CycleLog page (log period, symptoms, medications)
- [ ] WorkoutLog page (log workout, add exercises, templates)
- [ ] src/api/cycles.ts, workouts.ts, exercises.ts wired to pages

### Stage 6 — Frontend: remaining pages
- [ ] WorkoutHistory page (paginated list, filter by type)
- [ ] Insights page (charts, phase breakdown, exercise progression)
- [ ] Settings page (unit pref, cycle length, edit email/password, delete account)
- [ ] src/api/insights.ts, dashboard.ts, users.ts

### Stage 7 — Hosting
- [ ] GitHub repository created and pushed
- [ ] Railway account created
- [ ] PostgreSQL add-on created on Railway
- [ ] Backend deployed to Railway
- [ ] All env vars set on Railway
- [ ] Frontend deployed (Railway or Vercel)
- [ ] VITE_API_BASE_URL set to deployed backend URL
- [ ] Full end-to-end test on live URLs

---

## CURRENT SESSION RESULTS

### What was accomplished this session (Session 4)
1. exercises domain: `ExercisePreset` model, `seed.py` (79 presets across Push,
   Pull, Legs, Core, Cardio, Full Body), `GET /exercises/presets`,
   `GET /exercises/presets/{id}/last-logged`.
2. workouts domain: `Workout` + `WorkoutExercise` models (UUID PKs, cascade on
   user/workout FKs), full CRUD, exercise add/update/delete, save-as-template,
   list filters (`from`, `to`, `type`, `is_planned`, `is_template`, `skip`, `limit`).
3. Two migrations created and applied (schema + preset seed); downgrade/upgrade
   round-trip verified on local Postgres.
4. Test fixture seeds presets (spec §9). 32 new tests → 57 total, all green;
   ruff clean on all touched files.

### Current backend state
```
backend/
├── alembic/
│   └── versions/
│       ├── 13ababff6f70_initial_schema.py        ✓ user, cycleentry
│       ├── e943cccae0e9_cycles_updated_schema.py ✓ user.period_length_override
│       ├── ebcd0d5ff93e_workouts_and_exercises.py ✓ exercisepreset, workout, workoutexercise
│       └── 05cb2915128d_seed_exercise_presets.py  ✓ 79 presets (from app/exercises/seed.py)
├── app/
│   ├── main.py              ✓ auth, cycles, workouts, exercises routers
│   ├── auth/                ✓ full cookie auth
│   ├── users/               ✓ models/schemas; router + service still stubs
│   ├── cycles/              ✓ CRUD + phase inference + current phase
│   ├── workouts/
│   │   ├── models.py        ✓ Workout, WorkoutExercise, WorkoutType enum
│   │   ├── schemas.py       ✓ Create/Update/Read/Detail, exercise schemas, SaveAsTemplate
│   │   ├── service.py       ✓ CRUD, exercises, save_as_template, list filters
│   │   └── router.py        ✓ all §6 workout endpoints
│   └── exercises/
│       ├── models.py        ✓ ExercisePreset
│       ├── seed.py          ✓ EXERCISE_PRESETS list (shared by migration + tests)
│       ├── schemas.py       ✓ ExercisePresetRead, LastLoggedRead
│       ├── service.py       ✓ list_presets, get_last_logged
│       └── router.py        ✓ /presets, /presets/{id}/last-logged
└── tests/
    ├── conftest.py          ✓ client fixture, seeds exercise presets
    └── test_api.py          ✓ 57 tests, all passing
```

### Decisions made this session
- Save-as-template **copies** the workout + exercises into a new
  `is_template=true` row; the original stays in history.
- Only planned workouts (or templates) may have a future date → else 422.
- `GET /workouts` excludes templates unless `?is_template=true`; planned
  workouts included unless `?is_planned=false`.
- `last-logged` ignores planned + template workouts; returns `null` if never
  logged, 404 for an unknown preset.
- PATCH uses `exclude_unset` so nullable fields (rpe, notes, weight, preset/custom
  name) can be cleared; required workout fields reject explicit null. The
  "preset_id OR custom_name" rule is re-checked after every exercise update.
- `weight_kg` stored as DECIMAL(6,2), returned as a JSON number.
- `exercise_preset_id` FK has no cascade (presets are read-only; spec §4 only
  marks user/workout FKs as cascade).
- Postgres `workouttype` enum stores member **names** (`STRENGTH`), API uses
  lowercase values (`strength`). Transparent via the ORM; matters only for raw SQL.

### Known pre-existing issues (not touched)
- `ruff check` flags B904 in `app/auth/dependencies.py:32` and `app/auth/router.py:85`
  (`raise ... from err` inside `except`).

---

## Next session — Stage 3: symptoms, medications, dashboard, insights

### Next prompt draft

```
Following CLAUDE.md, implement the symptoms and medications domains.
Consult 03_tech_spec.md Section 4 (symptoms, medications tables) and Section 6
(API endpoints), and 02_user_stories.md for their acceptance criteria.
State your plan first.

1. symptoms/ — models (unique (user_id, date, symptom), Symptom enum), schemas,
   service, router: GET (?date= or ?from=&to=), POST, DELETE
2. medications/ — models, schemas, service, router: GET (?date= or ?from=&to=),
   POST, PATCH, DELETE
3. Register routers in main.py, import models in alembic/env.py
4. Migration: alembic revision --autogenerate + upgrade head
5. Tests in tests/test_api.py; run uv run pytest -v, fix failures

Then, in a follow-up prompt: dashboard/ (GET /dashboard/month) and insights/
(GET /insights/summary, GET /insights/exercise/{name}) — remember
is_planned and is_template workouts are excluded from insights.
```

---

## Key decisions log

| Decision | Choice | Reason |
|---|---|---|
| Backend framework | FastAPI | Type hints, auto docs, API-first |
| Database | PostgreSQL | Multi-user concurrent writes |
| ORM | SQLModel | Combines SQLAlchemy + Pydantic |
| Auth | HttpOnly cookies | Sensitive health data; XSS protection |
| Primary keys | UUID | No record count exposure, enumeration resistant |
| Package manager | uv | Faster than pip, auto venv |
| Frontend | React + TypeScript | Component model, type safety |
| Build tool | Vite | Fast HMR, CRA replacement |
| HTTP client | Axios | withCredentials support, interceptor for refresh |
| Date library | date-fns | Safe date arithmetic, no new Date() display issues |
| Styling | CSS Modules | No framework, per spec |
| Hosting | Railway | Free tier, PostgreSQL add-on, simpler than Render+Vercel |
| Architecture | Monorepo | Claude Code sees both sides at once |
| Structure | Domain folders | Scales better than flat routers/ |
| Build order | Reconcile → backend → frontend | Fix foundation before building up |
| Login response | Returns UserRead + sets cookies | Frontend gets user data on login without a separate /me call |
| conftest.py | client fixture lives there | Proper pytest convention; test_api.py is tests only |
| Cycles schema scope | Kept `notes` field + `GET /cycles/{id}` beyond tech-spec §6/§4 | Already implemented and tested; removing working, tested behavior wasn't asked for |
| Missed-period warning placement | Only on `POST /cycles` response (`CycleCreateResponse`) | Instruction scoped the warning to the create flow, not phase lookups |
| Save-as-template | Copies workout + exercises into a new template row | Original logged workout must stay in history |
| Future-dated workouts | Allowed only when `is_planned=true` (or template) | US-020: logged workouts are any date ≤ today |
| Preset seed source | `app/exercises/seed.py`, used by migration + test fixture | Spec §9 requires presets in test DB; one list keeps them in sync |
| PATCH semantics (workouts) | `exclude_unset` — explicit null clears nullable fields | Users must be able to clear RPE/weight or swap preset ↔ custom name |

---

## Important file locations

```
liftcycle/
├── CLAUDE.md              ← Claude Code reads this every task
├── PLAN.md                ← This file — session continuity
├── 01_pdr.md              ← Product requirements
├── 02_user_stories.md     ← User stories + acceptance criteria
├── 03_tech_spec.md        ← Authoritative tech reference
├── backend/
│   ├── .env               ← Secrets — never commit
│   ├── alembic/           ← 4 migrations applied (incl. preset seed)
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── auth/
│   │   ├── users/
│   │   ├── cycles/        ← CRUD + phase inference complete
│   │   ├── workouts/      ← CRUD + exercises + templates complete
│   │   ├── exercises/     ← presets (79 seeded) + last-logged complete
│   │   ├── symptoms/      ← future (Stage 3, NEXT STEP)
│   │   ├── medications/   ← future (Stage 3, NEXT STEP)
│   │   ├── dashboard/     ← future (Stage 3)
│   │   └── insights/      ← future (Stage 3)
│   └── tests/
│       ├── conftest.py    ← client fixture
│       └── test_api.py    ← 57 tests, all green
└── frontend/
    ├── src/
    │   ├── App.tsx        ← minimal shell
    │   ├── main.tsx       ← minimal
    │   └── index.css      ← empty
    └── vite.config.ts
```

---

## Commands reference

```bash
# Backend (run from backend/)
uv run uvicorn app.main:app --reload --port 8000
uv run pytest -v
uv run alembic upgrade head
uv run alembic revision --autogenerate -m "description"

# Frontend (run from frontend/)
npm run dev       # http://localhost:5173
npm run build
npm run lint

# Start next session
"Claude, continue with PLAN.md"
```

---

*Last updated: Session 4 complete. Stages 0–2 done (auth, cycles, workouts,
exercises). Next: Stage 3 — symptoms + medications, then dashboard + insights.*
