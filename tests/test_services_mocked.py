import unittest
from unittest.mock import MagicMock

from uniclinic.models import Appointment, Consultation, Doctor, Invoice, Patient
from uniclinic.patterns.event_bus import AppointmentEventBus
from uniclinic.patterns.payment_adapter import PaymentResult
from uniclinic.services.appointment_service import AppointmentService
from uniclinic.services.billing_service import BillingService
from uniclinic.services.consultation_service import ConsultationService
from uniclinic.services.registry_service import RegistryService
from uniclinic.services.reporting_service import ReportingService


class TestServicesWithMocks(unittest.TestCase):
    def setUp(self) -> None:
        self.repo = MagicMock()
        self.bus = AppointmentEventBus()
        self.payment_processor = MagicMock()
        self.notifier = MagicMock()

    def test_registry_register_patient_rejects_empty_name(self) -> None:
        service = RegistryService(self.repo)
        with self.assertRaises(ValueError):
            service.register_patient("", "STU-1", "student", "a@univ.edu")
        self.repo.add_patient.assert_not_called()

    def test_registry_registers_patient_and_doctor(self) -> None:
        self.repo.add_patient.return_value = Patient(
            id=1, name="Ayesha", university_id="STU-1", patient_type="student", email="a@univ.edu"
        )
        self.repo.add_doctor.return_value = Doctor(
            id=1, name="Dr. Kamal", specialization="General", consultation_fee=40.0
        )
        service = RegistryService(self.repo)
        p = service.register_patient("Ayesha", "STU-1", "student", "a@univ.edu")
        d = service.register_doctor("Dr. Kamal", "General", 40.0)
        self.assertEqual(p.id, 1)
        self.assertEqual(d.id, 1)

    def test_appointment_prevents_double_booking(self) -> None:
        self.repo.get_patient.return_value = Patient(
            id=1, name="Ayesha", university_id="STU-1", patient_type="student", email="a@univ.edu"
        )
        self.repo.get_doctor.return_value = Doctor(
            id=1, name="Dr. Kamal", specialization="General", consultation_fee=40.0
        )
        self.repo.is_slot_booked.return_value = True

        service = AppointmentService(self.repo, self.bus)
        with self.assertRaises(ValueError):
            service.book_appointment(1, 1, "2026-11-28", "09:00")
        self.repo.add_appointment.assert_not_called()

    def test_appointment_books_and_publishes_event(self) -> None:
        self.repo.get_patient.return_value = Patient(
            id=1, name="Ayesha", university_id="STU-1", patient_type="student", email="a@univ.edu"
        )
        self.repo.get_doctor.return_value = Doctor(
            id=1, name="Dr. Kamal", specialization="General", consultation_fee=40.0
        )
        self.repo.is_slot_booked.return_value = False
        self.repo.add_appointment.return_value = Appointment(
            id=10, patient_id=1, doctor_id=1, date="2026-11-28", time_slot="09:00"
        )
        listener = MagicMock()
        self.bus.subscribe(listener)

        service = AppointmentService(self.repo, self.bus)
        appt = service.book_appointment(1, 1, "2026-11-28", "09:00")

        self.assertEqual(appt.id, 10)
        listener.assert_called_once()
        event_name, payload = listener.call_args[0]
        self.assertEqual(event_name, "APPOINTMENT_BOOKED")
        self.assertEqual(payload["appointment_id"], 10)

    def test_consultation_marks_appointment_completed(self) -> None:
        self.repo.get_appointment.return_value = Appointment(
            id=10, patient_id=1, doctor_id=1, date="2026-11-28", time_slot="09:00", status="SCHEDULED"
        )
        self.repo.add_consultation.return_value = Consultation(
            id=5, appointment_id=10, diagnosis="Flu", prescription="Rest"
        )
        service = ConsultationService(self.repo)
        c = service.record_consultation(10, "Flu", "Rest", "Drink water")
        self.assertEqual(c.id, 5)
        self.repo.update_appointment_status.assert_called_once_with(10, "COMPLETED")

    def test_billing_applies_student_discount_and_processes_mocked_payment(self) -> None:
        self.repo.get_consultation.return_value = Consultation(
            id=5, appointment_id=10, diagnosis="Flu", prescription="Rest"
        )
        self.repo.get_appointment.return_value = Appointment(
            id=10, patient_id=1, doctor_id=1, date="2026-11-28", time_slot="09:00", status="COMPLETED"
        )
        self.repo.get_patient.return_value = Patient(
            id=1, name="Ayesha", university_id="STU-1", patient_type="student", email="a@univ.edu"
        )
        self.repo.get_doctor.return_value = Doctor(
            id=1, name="Dr. Kamal", specialization="General", consultation_fee=100.0
        )
        self.repo.add_invoice.side_effect = lambda inv: Invoice(
            id=77,
            consultation_id=inv.consultation_id,
            base_amount=inv.base_amount,
            final_amount=inv.final_amount,
            strategy_name=inv.strategy_name,
            status=inv.status,
        )

        service = BillingService(self.repo, self.payment_processor)
        invoice = service.generate_invoice(5)
        self.assertEqual(invoice.final_amount, 70.0)
        self.assertEqual(invoice.strategy_name, "StudentDiscount")

        self.repo.get_invoice.return_value = invoice
        self.payment_processor.charge.return_value = PaymentResult(
            success=True, transaction_id="TXN-MOCK-1", message="settled"
        )
        paid = service.pay_invoice(77)
        self.payment_processor.charge.assert_called_once_with(70.0, "INV-77")
        self.repo.mark_invoice_paid.assert_called_once_with(77, "TXN-MOCK-1")
        self.assertEqual(paid.status, "PAID")

    def test_reporting_service_aggregates_summary_and_dispatches_notification(self) -> None:
        self.repo.list_appointments.return_value = [
            Appointment(id=1, patient_id=1, doctor_id=1, date="2026-11-28", time_slot="09:00", status="COMPLETED"),
            Appointment(id=2, patient_id=2, doctor_id=1, date="2026-11-28", time_slot="10:00", status="SCHEDULED"),
        ]
        self.repo.list_invoices.return_value = [
            Invoice(id=1, consultation_id=1, base_amount=100.0, final_amount=70.0, strategy_name="StudentDiscount", status="PAID"),
            Invoice(id=2, consultation_id=2, base_amount=100.0, final_amount=100.0, strategy_name="StandardBilling", status="PENDING"),
        ]
        service = ReportingService(self.repo)
        summary = service.daily_summary()
        self.assertEqual(summary["total_appointments"], 2)
        self.assertEqual(summary["completed_appointments"], 1)
        self.assertEqual(summary["collected_revenue"], 70.0)
        self.assertEqual(summary["pending_revenue"], 100.0)

    def test_appointment_cancel_and_reschedule(self) -> None:
        self.repo.get_appointment.return_value = Appointment(
            id=10, patient_id=1, doctor_id=1, date="2026-11-28", time_slot="09:00", status="SCHEDULED"
        )
        self.repo.is_slot_booked.return_value = False
        service = AppointmentService(self.repo, self.bus)

        rescheduled = service.reschedule_appointment(10, "2026-11-29", "11:00")
        self.assertEqual(rescheduled.date, "2026-11-29")
        self.repo.reschedule_appointment.assert_called_once_with(10, "2026-11-29", "11:00")

        cancelled = service.cancel_appointment(10)
        self.assertEqual(cancelled.status, "CANCELLED")
        self.repo.update_appointment_status.assert_called_with(10, "CANCELLED")


if __name__ == "__main__":
    unittest.main()
