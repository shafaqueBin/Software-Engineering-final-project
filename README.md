# UniClinic — Campus Clinic Appointment & Billing System

A full-SDLC Software Engineering project implementing a **Campus Clinic Appointment, Consultation & Billing System** with 5 functional modules, SQLite persistence, 4 GoF design patterns, TDD unit tests with mocks, Git feature-branch workflow with PR reviews and conflict resolution, **GitHub Actions CI/CD**, and **OpenAPI 3.0 / Swagger UI** documentation.

## Functional Modules
1. **Patient & Doctor Registry** (`uniclinic/services/registry_service.py`) — Register and list patients (`student`, `staff`, `external`) and doctors.
2. **Appointment Scheduling** (`uniclinic/services/appointment_service.py`) — Book, reschedule, and cancel appointments with double-booking prevention.
3. **Consultation & Medical Records** (`uniclinic/services/consultation_service.py`) — Record diagnoses, prescriptions, and visit notes.
4. **Billing & Payment Processing** (`uniclinic/services/billing_service.py`) — Generate invoices with Strategy-based fee rules and process payments via a Payment Gateway Adapter.
5. **Notifications & Reporting** (`uniclinic/services/reporting_service.py`) — Dispatch confirmation/receipt notifications and generate daily clinic & revenue reports.

## Design Patterns Used
- **Strategy** (`BillingStrategy`): `StandardBillingStrategy`, `StudentDiscountStrategy`, `InsuranceBillingStrategy`
- **Factory Method** (`NotificationFactory`): `EmailNotifier`, `SMSNotifier`
- **Adapter** (`PaymentGatewayAdapter`): Adapts `ExternalPaymentSDK` to `PaymentProcessor`
- **Observer** (`AppointmentEventBus`): Decouples appointment events from notification & audit listeners

## Quick Start

### 1. Run the Web Application + Swagger/OpenAPI UI
```bash
python -m uniclinic.app
```
Then open:
- **Clinic Web App:** `http://127.0.0.1:8000/`
- **Interactive Swagger / OpenAPI Docs:** `http://127.0.0.1:8000/docs`
- **OpenAPI JSON Spec:** `http://127.0.0.1:8000/openapi.json`

### 2. Run Unit Tests & Coverage
```bash
python -m unittest discover -s tests -v
python scripts/run_coverage.py
```
Or with `pytest`:
```bash
pytest --cov=uniclinic --cov-report=term-missing
```

## Documentation
- [Requirements & Process Model](docs/01_requirements_and_process.md)
- [Design Patterns & UML](docs/02_design_patterns_and_uml.md)
- [Testing & Coverage Summary](docs/03_testing_and_coverage.md)
- [Configuration Management & Git Report](docs/04_git_and_cm_report.md)
- [Self-Directed Learning: GitHub Actions & OpenAPI](docs/05_new_tool_report.md)
- [Interactive Prototype](prototype/index.html)
