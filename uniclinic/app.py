"""HTTP Server and REST API for UniClinic."""

from dataclasses import asdict
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse

from uniclinic.config import AVAILABLE_TIME_SLOTS, DEFAULT_DB_PATH
from uniclinic.openapi_spec import SWAGGER_DOCS_HTML, build_openapi_spec
from uniclinic.patterns.event_bus import AppointmentEventBus
from uniclinic.patterns.payment_adapter import PaymentGatewayAdapter
from uniclinic.repository import SQLiteClinicRepository
from uniclinic.services.appointment_service import AppointmentService
from uniclinic.services.billing_service import BillingService
from uniclinic.services.consultation_service import ConsultationService
from uniclinic.services.registry_service import RegistryService
from uniclinic.services.reporting_service import ReportingService

STATIC_INDEX = Path(__file__).parent / "static" / "index.html"


class ClinicAppContext:
    """Wires repository, design patterns, and all five functional services."""

    def __init__(self, db_path: str = DEFAULT_DB_PATH) -> None:
        self.repo = SQLiteClinicRepository(db_path)
        self.event_bus = AppointmentEventBus()
        self.payment_adapter = PaymentGatewayAdapter()
        self.registry = RegistryService(self.repo)
        self.appointments = AppointmentService(self.repo, self.event_bus)
        self.consultations = ConsultationService(self.repo)
        self.billing = BillingService(self.repo, self.payment_adapter)
        self.reporting = ReportingService(self.repo)
        self.event_bus.subscribe(self.reporting.handle_appointment_event)

    def close(self) -> None:
        self.repo.close()


def make_handler(ctx: ClinicAppContext):
    """Create a BaseHTTPRequestHandler bound to the given ClinicAppContext."""

    class ClinicRequestHandler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args) -> None:  # noqa: A002
            return  # Keep test & server output clean

        def _send_json(self, status: int, payload: object) -> None:
            body = json.dumps(payload).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _send_html(self, status: int, html: str) -> None:
            body = html.encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _read_json(self) -> dict:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length) if length > 0 else b"{}"
            return json.loads(raw.decode("utf-8"))

        def do_GET(self) -> None:  # noqa: N802
            path = urlparse(self.path).path
            if path == "/":
                self._send_html(HTTPStatus.OK, STATIC_INDEX.read_text(encoding="utf-8"))
            elif path == "/docs":
                self._send_html(HTTPStatus.OK, SWAGGER_DOCS_HTML)
            elif path == "/openapi.json":
                self._send_json(HTTPStatus.OK, build_openapi_spec())
            elif path == "/api/slots":
                self._send_json(HTTPStatus.OK, list(AVAILABLE_TIME_SLOTS))
            elif path == "/api/patients":
                self._send_json(HTTPStatus.OK, [asdict(p) for p in ctx.registry.list_patients()])
            elif path == "/api/doctors":
                self._send_json(HTTPStatus.OK, [asdict(d) for d in ctx.registry.list_doctors()])
            elif path == "/api/appointments":
                self._send_json(HTTPStatus.OK, [asdict(a) for a in ctx.appointments.list_appointments()])
            elif path == "/api/consultations":
                self._send_json(HTTPStatus.OK, [asdict(c) for c in ctx.consultations.list_consultations()])
            elif path == "/api/invoices":
                self._send_json(HTTPStatus.OK, [asdict(i) for i in ctx.billing.list_invoices()])
            elif path == "/api/reports/summary":
                self._send_json(
                    HTTPStatus.OK,
                    {
                        "summary": ctx.reporting.daily_summary(),
                        "notifications": ctx.reporting.list_notifications(),
                    },
                )
            else:
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found"})

        def do_POST(self) -> None:  # noqa: N802
            path = urlparse(self.path).path
            try:
                data = self._read_json()
                if path == "/api/patients":
                    p = ctx.registry.register_patient(
                        name=data.get("name", ""),
                        university_id=data.get("university_id", ""),
                        patient_type=data.get("patient_type", "student"),
                        email=data.get("email", ""),
                        phone=data.get("phone", ""),
                    )
                    self._send_json(HTTPStatus.CREATED, asdict(p))
                elif path == "/api/doctors":
                    d = ctx.registry.register_doctor(
                        name=data.get("name", ""),
                        specialization=data.get("specialization", ""),
                        consultation_fee=float(data.get("consultation_fee", 0)),
                    )
                    self._send_json(HTTPStatus.CREATED, asdict(d))
                elif path == "/api/appointments":
                    a = ctx.appointments.book_appointment(
                        patient_id=int(data["patient_id"]),
                        doctor_id=int(data["doctor_id"]),
                        date=data["date"],
                        time_slot=data["time_slot"],
                    )
                    self._send_json(HTTPStatus.CREATED, asdict(a))
                elif path.startswith("/api/appointments/") and path.endswith("/cancel"):
                    appt_id = int(path.split("/")[3])
                    a = ctx.appointments.cancel_appointment(appt_id)
                    self._send_json(HTTPStatus.OK, asdict(a))
                elif path == "/api/consultations":
                    c = ctx.consultations.record_consultation(
                        appointment_id=int(data["appointment_id"]),
                        diagnosis=data.get("diagnosis", ""),
                        prescription=data.get("prescription", ""),
                        notes=data.get("notes", ""),
                    )
                    inv = ctx.billing.generate_invoice(c.id)
                    self._send_json(HTTPStatus.CREATED, {"consultation": asdict(c), "invoice": asdict(inv)})
                elif path.startswith("/api/invoices/") and path.endswith("/pay"):
                    inv_id = int(path.split("/")[3])
                    inv = ctx.billing.pay_invoice(inv_id)
                    self._send_json(HTTPStatus.OK, asdict(inv))
                else:
                    self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found"})
            except (ValueError, KeyError, RuntimeError) as exc:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})

    return ClinicRequestHandler


def create_server(
    host: str = "127.0.0.1", port: int = 8000, db_path: Optional[str] = None
) -> tuple[ThreadingHTTPServer, ClinicAppContext]:
    """Create and return an HTTP server and its ClinicAppContext."""
    ctx = ClinicAppContext(db_path or DEFAULT_DB_PATH)
    server = ThreadingHTTPServer((host, port), make_handler(ctx))
    return server, ctx


def main() -> None:
    server, ctx = create_server()
    print("UniClinic running at http://127.0.0.1:8000/ (OpenAPI Docs at /docs)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        ctx.close()


if __name__ == "__main__":
    main()
