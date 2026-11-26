"""Domain dataclasses for UniClinic."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Patient:
    """Represents a registered clinic patient."""

    name: str
    university_id: str
    patient_type: str  # "student", "staff", "insured", "external"
    email: str
    phone: str = ""
    id: Optional[int] = None


@dataclass
class Doctor:
    """Represents a clinic doctor."""

    name: str
    specialization: str
    consultation_fee: float
    id: Optional[int] = None


@dataclass
class Appointment:
    """Represents a scheduled patient-doctor appointment."""

    patient_id: int
    doctor_id: int
    date: str
    time_slot: str
    status: str = "SCHEDULED"  # "SCHEDULED", "COMPLETED", "CANCELLED"
    id: Optional[int] = None


@dataclass
class Consultation:
    """Represents a medical consultation record for an appointment."""

    appointment_id: int
    diagnosis: str
    prescription: str
    notes: str = ""
    id: Optional[int] = None


@dataclass
class Invoice:
    """Represents a billing invoice for a consultation."""

    consultation_id: int
    base_amount: float
    final_amount: float
    strategy_name: str
    status: str = "PENDING"  # "PENDING", "PAID"
    transaction_id: Optional[str] = None
    id: Optional[int] = None
