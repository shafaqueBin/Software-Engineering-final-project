"""SQLite persistence layer for UniClinic."""

import sqlite3
from typing import Optional

from uniclinic.models import Appointment, Consultation, Doctor, Invoice, Patient


class SQLiteClinicRepository:
    """Repository backed by SQLite for all five UniClinic domain entities."""

    def __init__(self, db_path: str = "uniclinic.db") -> None:
        self._conn = sqlite3.connect(db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._create_tables()

    def _create_tables(self) -> None:
        self._conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS patients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                university_id TEXT NOT NULL,
                patient_type TEXT NOT NULL,
                email TEXT NOT NULL,
                phone TEXT NOT NULL DEFAULT ''
            );
            CREATE TABLE IF NOT EXISTS doctors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                specialization TEXT NOT NULL,
                consultation_fee REAL NOT NULL
            );
            CREATE TABLE IF NOT EXISTS appointments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                doctor_id INTEGER NOT NULL,
                date TEXT NOT NULL,
                time_slot TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'SCHEDULED'
            );
            CREATE TABLE IF NOT EXISTS consultations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                appointment_id INTEGER NOT NULL,
                diagnosis TEXT NOT NULL,
                prescription TEXT NOT NULL,
                notes TEXT NOT NULL DEFAULT ''
            );
            CREATE TABLE IF NOT EXISTS invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                consultation_id INTEGER NOT NULL,
                base_amount REAL NOT NULL,
                final_amount REAL NOT NULL,
                strategy_name TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'PENDING',
                transaction_id TEXT
            );
            CREATE TABLE IF NOT EXISTS notifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                channel TEXT NOT NULL,
                recipient TEXT NOT NULL,
                message TEXT NOT NULL
            );
            """
        )
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()

    # --- Patients ---
    def add_patient(self, patient: Patient) -> Patient:
        cur = self._conn.execute(
            "INSERT INTO patients (name, university_id, patient_type, email, phone) VALUES (?, ?, ?, ?, ?)",
            (patient.name, patient.university_id, patient.patient_type, patient.email, patient.phone),
        )
        self._conn.commit()
        patient.id = cur.lastrowid
        return patient

    def get_patient(self, patient_id: int) -> Optional[Patient]:
        row = self._conn.execute("SELECT * FROM patients WHERE id = ?", (patient_id,)).fetchone()
        return Patient(**dict(row)) if row else None

    def list_patients(self) -> list[Patient]:
        rows = self._conn.execute("SELECT * FROM patients ORDER BY id").fetchall()
        return [Patient(**dict(r)) for r in rows]

    # --- Doctors ---
    def add_doctor(self, doctor: Doctor) -> Doctor:
        cur = self._conn.execute(
            "INSERT INTO doctors (name, specialization, consultation_fee) VALUES (?, ?, ?)",
            (doctor.name, doctor.specialization, doctor.consultation_fee),
        )
        self._conn.commit()
        doctor.id = cur.lastrowid
        return doctor

    def get_doctor(self, doctor_id: int) -> Optional[Doctor]:
        row = self._conn.execute("SELECT * FROM doctors WHERE id = ?", (doctor_id,)).fetchone()
        return Doctor(**dict(row)) if row else None

    def list_doctors(self) -> list[Doctor]:
        rows = self._conn.execute("SELECT * FROM doctors ORDER BY id").fetchall()
        return [Doctor(**dict(r)) for r in rows]

    # --- Appointments ---
    def is_slot_booked(self, doctor_id: int, date: str, time_slot: str) -> bool:
        row = self._conn.execute(
            """
            SELECT 1 FROM appointments
            WHERE doctor_id = ? AND date = ? AND time_slot = ? AND status != 'CANCELLED'
            """,
            (doctor_id, date, time_slot),
        ).fetchone()
        return row is not None

    def add_appointment(self, appointment: Appointment) -> Appointment:
        cur = self._conn.execute(
            "INSERT INTO appointments (patient_id, doctor_id, date, time_slot, status) VALUES (?, ?, ?, ?, ?)",
            (appointment.patient_id, appointment.doctor_id, appointment.date, appointment.time_slot, appointment.status),
        )
        self._conn.commit()
        appointment.id = cur.lastrowid
        return appointment

    def get_appointment(self, appointment_id: int) -> Optional[Appointment]:
        row = self._conn.execute("SELECT * FROM appointments WHERE id = ?", (appointment_id,)).fetchone()
        return Appointment(**dict(row)) if row else None

    def list_appointments(self) -> list[Appointment]:
        rows = self._conn.execute("SELECT * FROM appointments ORDER BY id").fetchall()
        return [Appointment(**dict(r)) for r in rows]

    def update_appointment_status(self, appointment_id: int, status: str) -> None:
        self._conn.execute("UPDATE appointments SET status = ? WHERE id = ?", (status, appointment_id))
        self._conn.commit()

    def reschedule_appointment(self, appointment_id: int, date: str, time_slot: str) -> None:
        self._conn.execute(
            "UPDATE appointments SET date = ?, time_slot = ? WHERE id = ?",
            (date, time_slot, appointment_id),
        )
        self._conn.commit()

    # --- Consultations ---
    def add_consultation(self, consultation: Consultation) -> Consultation:
        cur = self._conn.execute(
            "INSERT INTO consultations (appointment_id, diagnosis, prescription, notes) VALUES (?, ?, ?, ?)",
            (consultation.appointment_id, consultation.diagnosis, consultation.prescription, consultation.notes),
        )
        self._conn.commit()
        consultation.id = cur.lastrowid
        return consultation

    def get_consultation(self, consultation_id: int) -> Optional[Consultation]:
        row = self._conn.execute("SELECT * FROM consultations WHERE id = ?", (consultation_id,)).fetchone()
        return Consultation(**dict(row)) if row else None

    def list_consultations(self) -> list[Consultation]:
        rows = self._conn.execute("SELECT * FROM consultations ORDER BY id").fetchall()
        return [Consultation(**dict(r)) for r in rows]

    def list_consultations_by_patient(self, patient_id: int) -> list[Consultation]:
        rows = self._conn.execute(
            """
            SELECT c.* FROM consultations c
            JOIN appointments a ON a.id = c.appointment_id
            WHERE a.patient_id = ?
            ORDER BY c.id
            """,
            (patient_id,),
        ).fetchall()
        return [Consultation(**dict(r)) for r in rows]

    # --- Invoices ---
    def add_invoice(self, invoice: Invoice) -> Invoice:
        cur = self._conn.execute(
            """
            INSERT INTO invoices (consultation_id, base_amount, final_amount, strategy_name, status, transaction_id)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                invoice.consultation_id,
                invoice.base_amount,
                invoice.final_amount,
                invoice.strategy_name,
                invoice.status,
                invoice.transaction_id,
            ),
        )
        self._conn.commit()
        invoice.id = cur.lastrowid
        return invoice

    def get_invoice(self, invoice_id: int) -> Optional[Invoice]:
        row = self._conn.execute("SELECT * FROM invoices WHERE id = ?", (invoice_id,)).fetchone()
        return Invoice(**dict(row)) if row else None

    def list_invoices(self) -> list[Invoice]:
        rows = self._conn.execute("SELECT * FROM invoices ORDER BY id").fetchall()
        return [Invoice(**dict(r)) for r in rows]

    def mark_invoice_paid(self, invoice_id: int, transaction_id: str) -> None:
        self._conn.execute(
            "UPDATE invoices SET status = 'PAID', transaction_id = ? WHERE id = ?",
            (transaction_id, invoice_id),
        )
        self._conn.commit()

    # --- Notifications Log ---
    def log_notification(self, channel: str, recipient: str, message: str) -> None:
        self._conn.execute(
            "INSERT INTO notifications (channel, recipient, message) VALUES (?, ?, ?)",
            (channel, recipient, message),
        )
        self._conn.commit()

    def list_notifications(self) -> list[dict]:
        rows = self._conn.execute("SELECT * FROM notifications ORDER BY id DESC").fetchall()
        return [dict(r) for r in rows]
