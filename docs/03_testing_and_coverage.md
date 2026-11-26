# UniClinic — Software Testing & Coverage Summary

## 1. Test-Driven Development (TDD) Approach
Every module was developed following the **Red → Green → Refactor** cycle:
1. **Red:** Wrote failing unit tests in `tests/test_patterns.py`, `tests/test_services_mocked.py`, and `tests/test_repository_sqlite.py` before implementing the production classes.
2. **Green:** Implemented the minimal, clean production code in `uniclinic/` until all assertions passed.
3. **Refactor:** Extracted shared validation (`_validate_base_fee`), unified strategy lookup (`get_billing_strategy`), and isolated HTTP handling (`make_handler`).

---

## 2. Mocking External Dependencies
In `tests/test_services_mocked.py` and `tests/test_patterns.py`, `unittest.mock.MagicMock` isolates business logic from external boundaries:
- **Database / Repository:** `self.repo = MagicMock()` verifies that `RegistryService`, `AppointmentService`, `ConsultationService`, `BillingService`, and `ReportingService` enforce domain rules (e.g., double-booking prevention, student discount calculation) without touching SQLite.
- **Payment Gateway:** `mock_sdk = MagicMock(spec=ExternalPaymentSDK)` and `self.payment_processor = MagicMock()` verify dollar-to-cent conversion (`28.50 -> 2850`) and invoice status transitions (`PENDING -> PAID`) without making real financial calls.
- **Observer Listeners:** `listener = MagicMock()` verifies `AppointmentEventBus` publishes `APPOINTMENT_BOOKED` payloads to subscribers.

---

## 3. Test Suite Overview (19 Tests)
| Test File | Scope | Count |
|---|---|---|
| `tests/test_patterns.py` | Strategy, Factory Method, Adapter, Observer | 9 |
| `tests/test_services_mocked.py` | All 5 service modules with `MagicMock` | 8 |
| `tests/test_repository_sqlite.py` | SQLite persistence roundtrip (`:memory:`) | 1 |
| `tests/test_api.py` | End-to-end REST API + OpenAPI `/openapi.json` & `/docs` | 1 |

Run locally via:
```bash
python -m unittest discover -s tests -v
python scripts/run_coverage.py
```
