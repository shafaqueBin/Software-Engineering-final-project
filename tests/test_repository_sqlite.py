import unittest

from uniclinic.models import Appointment, Consultation, Doctor, Invoice, Patient
from uniclinic.repository import SQLiteClinicRepository


class TestSQLiteRepository(unittest.TestCase):
    def setUp(self) -> None:
        self.repo = SQLiteClinicRepository(":memory:")

    def tearDown(self) -> None:
        self.repo.close()

    def test_full_persistence_roundtrip(self) -> None:
        p = self.repo.add_patient(
            Patient(name="Tariq", university_id="STF-02", patient_type="staff", email="t@univ.edu")
        )
        d = self.repo.add_doctor(
            Doctor(name="Dr. Nadia", specialization="Dermatology", consultation_fee=60.0)
        )
        self.assertEqual(len(self.repo.list_patients()), 1)
        self.assertEqual(len(self.repo.list_doctors()), 1)

        appt = self.repo.add_appointment(
            Appointment(patient_id=p.id, doctor_id=d.id, date="2026-11-28", time_slot="10:00")
        )
        self.assertTrue(self.repo.is_slot_booked(d.id, "2026-11-28", "10:00"))
        self.repo.update_appointment_status(appt.id, "COMPLETED")
        self.assertEqual(self.repo.get_appointment(appt.id).status, "COMPLETED")

        cons = self.repo.add_consultation(
            Consultation(appointment_id=appt.id, diagnosis="Rash", prescription="Cream")
        )
        self.assertEqual(len(self.repo.list_consultations_by_patient(p.id)), 1)

        inv = self.repo.add_invoice(
            Invoice(
                consultation_id=cons.id,
                base_amount=60.0,
                final_amount=60.0,
                strategy_name="StandardBilling",
            )
        )
        self.repo.mark_invoice_paid(inv.id, "TXN-123")
        updated_inv = self.repo.get_invoice(inv.id)
        self.assertEqual(updated_inv.status, "PAID")
        self.assertEqual(updated_inv.transaction_id, "TXN-123")


if __name__ == "__main__":
    unittest.main()
