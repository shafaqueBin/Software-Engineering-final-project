# UniClinic — Requirements & Process Model

## 1. Project Overview
**UniClinic** is a Campus Clinic Appointment, Consultation, and Billing Management System designed for university health centers. It enables receptionists, doctors, and students/patients to manage registrations, schedule conflict-free appointments, record consultations, calculate fees with flexible billing rules, process payments, and generate operational reports.

---

## 2. Chosen Process Model: Iterative & Incremental (Agile-inspired)
### Why Incremental / Agile?
- **Justification:** The system has five distinct, loosely coupled functional modules (Patients/Doctors, Appointments, Consultations, Billing, Notifications/Reporting). Delivering the system in small increments allows each module to be designed, tested with TDD, and verified independently before integrating the next layer.
- **Why not Waterfall?** Waterfall delays working software and testing until the end, making requirement adjustments (such as adding new billing discount rules or notification channels) costly.
- **Increments:**
  1. **Increment 1:** Core domain models, SQLite persistence, and Patient/Doctor Registry.
  2. **Increment 2:** Appointment Scheduling with slot conflict detection & Observer events.
  3. **Increment 3:** Consultation Records & Billing Engine (Strategy + Payment Adapter).
  4. **Increment 4:** Notifications, Reporting, Web UI, and OpenAPI/Swagger documentation.

---

## 3. Functional Requirements & User Stories

### Module 1: Patient & Doctor Management
- **FR-1.1:** Register a new patient with name, student/staff ID, email, phone, and patient type (`student`, `staff`, `external`).
- **FR-1.2:** Register a doctor with name, specialization, consultation fee, and available time slots.
- **FR-1.3:** Search and list registered patients and doctors.
- *User Story:* "As a clinic receptionist, I want to register students and doctors with their contact details and specializations so that appointments can be booked accurately."

### Module 2: Appointment Scheduling
- **FR-2.1:** Book an appointment for a patient with a doctor at a specific date and time slot.
- **FR-2.2:** Prevent double-booking of a doctor for the same date and time slot.
- **FR-2.3:** Reschedule or cancel an existing appointment.
- *User Story:* "As a patient, I want to book or reschedule an available slot with a doctor without double-booking conflicts."

### Module 3: Consultation & Medical Records
- **FR-3.1:** Record a consultation for a completed appointment, including diagnosis, prescription, and doctor notes.
- **FR-3.2:** Retrieve a patient's medical/consultation history.
- *User Story:* "As a doctor, I want to log diagnosis and prescriptions linked to an appointment so the patient's visit history is preserved."

### Module 4: Billing & Payment Processing
- **FR-4.1:** Automatically generate an invoice for a consultation using the applicable billing strategy (Standard, Student Discount, or Insurance Coverage).
- **FR-4.2:** Process invoice payment via an external payment gateway adapter and update invoice status (`PENDING` -> `PAID`).
- *User Story:* "As a cashier, I want the system to apply student or insurance discounts automatically and process payments reliably."

### Module 5: Notifications & Reporting
- **FR-5.1:** Send appointment confirmation and payment receipt notifications via configurable channels (Email / SMS).
- **FR-5.2:** Generate a daily clinic summary report (total appointments, completed visits, total revenue).
- *User Story:* "As a clinic manager, I want automated booking confirmations and a daily revenue/appointment summary report."

---

## 4. Non-Functional Requirements
- **NFR-1 (Persistence):** All domain entities (patients, doctors, appointments, consultations, invoices) must persist in an SQLite database (`uniclinic.db`).
- **NFR-2 (Extensibility):** New billing strategies, notification channels, or payment gateways must be addable without modifying existing core service classes (Open/Closed Principle).
- **NFR-3 (Testability & Reliability):** Core business logic must achieve >= 85% unit test coverage using TDD and mocked external dependencies.
- **NFR-4 (Usability & API Documentation):** Provide an intuitive web UI and interactive OpenAPI (Swagger) documentation for all REST endpoints.
- **NFR-5 (Maintainability):** Clean layered architecture (`models`, `repositories`, `services`, `patterns`, `api`, `ui`) with type hints and docstrings.
