# UniClinic — Self-Directed Learning: New Tools & Techniques

## Selected Tools Beyond the Syllabus
1. **GitHub Actions (CI/CD)** — `.github/workflows/ci.yml`
2. **OpenAPI 3.0 / Swagger API Explorer** — `uniclinic/openapi_spec.py` (`/openapi.json` & `/docs`)

---

## 1. GitHub Actions CI/CD (`.github/workflows/ci.yml`)
- **What was learned:** Automated workflow triggers (`on: push`, `on: pull_request`), matrix/runtime setup (`actions/setup-python@v5`), dependency caching/installation, and automated quality gates (`--cov-fail-under=85`).
- **How it is applied to UniClinic:** Every push to `main`, `feat/*`, or `fix/*` and every Pull Request targeting `main` automatically executes the unit test suite and enforces the 85% coverage threshold before merge.

---

## 2. OpenAPI 3.0 Specification & Interactive Explorer
- **What was learned:** Structuring machine-readable REST API contracts using the OpenAPI 3.0.3 schema (`info`, `paths`, `requestBody`, `responses`) and serving an interactive browser-based API explorer (`/docs`).
- **How it is applied to UniClinic:** `uniclinic/openapi_spec.py` defines the formal contract for all 8 clinic endpoints, and `tests/test_api.py` verifies both `/openapi.json` and `/docs` in automated tests.
