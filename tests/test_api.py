import io
import json
import unittest

from uniclinic.app import ClinicAppContext, make_handler


class _FakeSocket:
    def __init__(self, raw_request: bytes) -> None:
        self._rfile = io.BytesIO(raw_request)
        self._wfile = io.BytesIO()

    def makefile(self, mode: str, *args, **kwargs):
        return self._rfile if "r" in mode else self._wfile

    def sendall(self, data: bytes) -> None:
        self._wfile.write(data)

    def close(self) -> None:
        pass


class TestClinicAPI(unittest.TestCase):
    def setUp(self) -> None:
        self.ctx = ClinicAppContext(db_path=":memory:")
        self.handler_cls = make_handler(self.ctx)

    def tearDown(self) -> None:
        self.ctx.close()

    def _request(self, method: str, path: str, body: dict | None = None) -> tuple[int, dict | list | str]:
        payload = json.dumps(body).encode("utf-8") if body is not None else b""
        headers = f"{method} {path} HTTP/1.1\r\nHost: localhost\r\n"
        if body is not None:
            headers += f"Content-Type: application/json\r\nContent-Length: {len(payload)}\r\n"
        headers += "\r\n"
        sock = _FakeSocket(headers.encode("utf-8") + payload)
        self.handler_cls(sock, ("127.0.0.1", 0), None)
        raw_resp = sock._wfile.getvalue().decode("utf-8")
        head, resp_body = raw_resp.split("\r\n\r\n", 1)
        status = int(head.splitlines()[0].split()[1])
        is_json = "application/json" in head
        return status, (json.loads(resp_body) if is_json else resp_body)

    def test_end_to_end_clinic_workflow_and_openapi(self) -> None:
        status, spec = self._request("GET", "/openapi.json")
        self.assertEqual(status, 200)
        self.assertEqual(spec["openapi"], "3.0.3")
        self.assertIn("/api/appointments", spec["paths"])

        status, docs_html = self._request("GET", "/docs")
        self.assertEqual(status, 200)
        self.assertIn("UniClinic OpenAPI 3.0 Explorer", docs_html)

        status, ui_html = self._request("GET", "/")
        self.assertEqual(status, 200)
        self.assertIn("UniClinic", ui_html)

        status, p = self._request(
            "POST",
            "/api/patients",
            {"name": "Ayesha", "university_id": "STU-10", "patient_type": "student", "email": "a@univ.edu"},
        )
        self.assertEqual(status, 201)

        status, d = self._request(
            "POST",
            "/api/doctors",
            {"name": "Dr. Kamal", "specialization": "General", "consultation_fee": 100.0},
        )
        self.assertEqual(status, 201)

        status, appt = self._request(
            "POST",
            "/api/appointments",
            {"patient_id": p["id"], "doctor_id": d["id"], "date": "2026-11-28", "time_slot": "09:00"},
        )
        self.assertEqual(status, 201)

        status, cons_res = self._request(
            "POST",
            "/api/consultations",
            {"appointment_id": appt["id"], "diagnosis": "Cold", "prescription": "Vitamin C"},
        )
        self.assertEqual(status, 201)
        inv = cons_res["invoice"]
        self.assertEqual(inv["final_amount"], 70.0)

        status, paid = self._request("POST", f"/api/invoices/{inv['id']}/pay", {})
        self.assertEqual(status, 200)
        self.assertEqual(paid["status"], "PAID")

        status, report = self._request("GET", "/api/reports/summary")
        self.assertEqual(status, 200)
        self.assertEqual(report["summary"]["collected_revenue"], 70.0)
        self.assertEqual(len(report["notifications"]), 1)

        for ep in ("/api/slots", "/api/patients", "/api/doctors", "/api/appointments", "/api/consultations", "/api/invoices"):
            st, _ = self._request("GET", ep)
            self.assertEqual(st, 200)


if __name__ == "__main__":
    unittest.main()
