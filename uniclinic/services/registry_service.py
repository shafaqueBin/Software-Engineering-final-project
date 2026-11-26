"""Module 1: Patient & Doctor Registry Service."""

from uniclinic.models import Doctor, Patient


class RegistryService:
    """Handles patient and doctor registration and lookups."""

    def __init__(self, repo) -> None:
        self._repo = repo

    def register_patient(
        self,
        name: str,
        university_id: str,
        patient_type: str,
        email: str,
        phone: str = "",
    ) -> Patient:
        if not name.strip() or not university_id.strip() or not email.strip():
            raise ValueError("Patient name, university_id, and email are required")
        patient = Patient(
            name=name.strip(),
            university_id=university_id.strip(),
            patient_type=patient_type.strip().lower(),
            email=email.strip(),
            phone=phone.strip(),
        )
        return self._repo.add_patient(patient)

    def register_doctor(
        self, name: str, specialization: str, consultation_fee: float
    ) -> Doctor:
        if not name.strip() or not specialization.strip():
            raise ValueError("Doctor name and specialization are required")
        if consultation_fee < 0:
            raise ValueError("Consultation fee cannot be negative")
        doctor = Doctor(
            name=name.strip(),
            specialization=specialization.strip(),
            consultation_fee=float(consultation_fee),
        )
        return self._repo.add_doctor(doctor)

    def list_patients(self) -> list[Patient]:
        return self._repo.list_patients()

    def list_doctors(self) -> list[Doctor]:
        return self._repo.list_doctors()
