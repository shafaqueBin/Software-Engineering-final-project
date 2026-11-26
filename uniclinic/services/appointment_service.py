"""Module 2: Appointment Scheduling Service."""

from typing import Optional

from uniclinic.models import Appointment
from uniclinic.patterns.event_bus import AppointmentEventBus


class AppointmentService:
    """Manages appointment booking, rescheduling, and cancellation."""

    def __init__(self, repo, event_bus: Optional[AppointmentEventBus] = None) -> None:
        self._repo = repo
        self._event_bus = event_bus or AppointmentEventBus()

    def book_appointment(
        self, patient_id: int, doctor_id: int, date: str, time_slot: str
    ) -> Appointment:
        patient = self._repo.get_patient(patient_id)
        if patient is None:
            raise ValueError(f"Patient {patient_id} not found")
        doctor = self._repo.get_doctor(doctor_id)
        if doctor is None:
            raise ValueError(f"Doctor {doctor_id} not found")
        if self._repo.is_slot_booked(doctor_id, date, time_slot):
            raise ValueError(f"Slot {date} {time_slot} is already booked for doctor {doctor_id}")

        appt = self._repo.add_appointment(
            Appointment(
                patient_id=patient_id,
                doctor_id=doctor_id,
                date=date,
                time_slot=time_slot,
            )
        )
        self._event_bus.publish(
            "APPOINTMENT_BOOKED",
            {
                "appointment_id": appt.id,
                "patient_email": patient.email,
                "patient_name": patient.name,
                "doctor_name": doctor.name,
                "date": date,
                "time_slot": time_slot,
            },
        )
        return appt

    def cancel_appointment(self, appointment_id: int) -> Appointment:
        appt = self._repo.get_appointment(appointment_id)
        if appt is None:
            raise ValueError(f"Appointment {appointment_id} not found")
        self._repo.update_appointment_status(appointment_id, "CANCELLED")
        appt.status = "CANCELLED"
        self._event_bus.publish("APPOINTMENT_CANCELLED", {"appointment_id": appointment_id})
        return appt

    def reschedule_appointment(
        self, appointment_id: int, new_date: str, new_slot: str
    ) -> Appointment:
        appt = self._repo.get_appointment(appointment_id)
        if appt is None:
            raise ValueError(f"Appointment {appointment_id} not found")
        if self._repo.is_slot_booked(appt.doctor_id, new_date, new_slot):
            raise ValueError(f"Slot {new_date} {new_slot} is already booked")
        self._repo.reschedule_appointment(appointment_id, new_date, new_slot)
        appt.date = new_date
        appt.time_slot = new_slot
        return appt

    def list_appointments(self) -> list[Appointment]:
        return self._repo.list_appointments()
