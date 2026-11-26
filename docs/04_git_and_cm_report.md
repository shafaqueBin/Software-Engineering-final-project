# UniClinic — Configuration Management & Git Report

## 1. Branch Naming Convention
All development followed a consistent `<type>/<scope>` convention:
- `main` — Production-ready integration branch
- `feat/core-models-and-patterns` — Domain models + 4 GoF design patterns
- `feat/persistence-and-services` — SQLite repository + 5 functional services
- `feat/evening-slots` — Evening clinic hours (`17:00`, `18:00`)
- `feat/lunch-slot` — Midday clinic hours (`12:00`, `13:00`)
- `feat/web-ui-openapi` — HTTP server, Web UI, and OpenAPI 3.0 Explorer

---

## 2. Pull Request Review Log
1. **PR #1 (`feat/core-models-and-patterns` → `main`) — ACCEPTED**
   - *Reviewer Note:* All 9 TDD pattern tests pass; Strategy, Factory, Adapter, and Observer are cleanly decoupled. Merged with `--no-ff`.
2. **PR #2 (`feat/persistence-and-services` → `main`) — ACCEPTED**
   - *Reviewer Note:* SQLite persistence and 5 service modules verified with `MagicMock` isolation. Merged with `--no-ff`.
3. **PR #3 (`feat/evening-slots` → `main`) — ACCEPTED**
   - *Reviewer Note:* Added `17:00` and `18:00` to `AVAILABLE_TIME_SLOTS` in `uniclinic/config.py`.
4. **PR #4 (`feat/lunch-slot` → `main`) — REVISED (Merge Conflict Resolved)**
   - *Reviewer Note:* Initially conflicted with PR #3 on `AVAILABLE_TIME_SLOTS` in `uniclinic/config.py`. Requested revision to preserve both midday (`12:00`, `13:00`) and evening (`17:00`, `18:00`) slots before merging.

---

## 3. Merge Conflict & Resolution Note
- **Where it occurred:** `uniclinic/config.py` line 5 (`AVAILABLE_TIME_SLOTS`) when merging `feat/lunch-slot` into `main` after `feat/evening-slots` had already been merged.
- **Git conflict markers observed:**
  ```python
  <<<<<<< HEAD
  AVAILABLE_TIME_SLOTS = ("09:00", "10:00", "11:00", "14:00", "15:00", "16:00", "17:00", "18:00")
  =======
  AVAILABLE_TIME_SLOTS = ("09:00", "10:00", "11:00", "12:00", "13:00", "14:00", "15:00", "16:00")
  >>>>>>> feat/lunch-slot
  ```
- **How it was resolved:** Combined both feature branches' additions in chronological order (`09:00` through `18:00`), staged `uniclinic/config.py`, and committed the merge resolution on `main`.
