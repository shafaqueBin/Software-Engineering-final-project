"""Module 3: Consultation & Medical Records Service."""

from uniclinic.models import Consultation


class ConsultationService:
    """Records consultations and retrieves patient medical history."""

    def __init__(self, repo) -> None:
        self._repo = repo

    def record_consultation(
        self, appointment_id: int, diagnosis: str, prescription: str, notes: str = ""
    ) -> Consultation:
        appt = self._repo.get_appointment(appointment_id)
        if appt is None:
            raise ValueError(f"Appointment {appointment_id} not found")
        if appt.status == "CANCELLED":
            raise ValueError("Cannot record consultation for a cancelled appointment")
        if not diagnosis.strip() or not prescription.strip():
            raise ValueError("Diagnosis and prescription are required")

        consultation = self._repo.add_consultation(
            Consultation(
                appointment_id=appointment_id,
                diagnosis=diagnosis.strip(),
                prescription=prescription.strip(),
                notes=notes.strip(),
            )
        )
        self._repo.update_appointment_status(appointment_id, "COMPLETED")
        return consultation

    def get_patient_history(self, patient_id: int) -> list[Consultation]:
        return self._repo.list_consultations_by_patient(patient_id)

    def list_consultations(self) -> list[Consultation]:
        return self._repo.list_consultations()
