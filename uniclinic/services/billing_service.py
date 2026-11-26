"""Module 4: Billing & Payment Processing Service."""

from uniclinic.models import Invoice
from uniclinic.patterns.billing_strategy import get_billing_strategy
from uniclinic.patterns.payment_adapter import PaymentProcessor


class BillingService:
    """Generates invoices using BillingStrategy and processes payments via PaymentProcessor."""

    def __init__(self, repo, payment_processor: PaymentProcessor) -> None:
        self._repo = repo
        self._payment_processor = payment_processor

    def generate_invoice(self, consultation_id: int) -> Invoice:
        consultation = self._repo.get_consultation(consultation_id)
        if consultation is None:
            raise ValueError(f"Consultation {consultation_id} not found")
        appt = self._repo.get_appointment(consultation.appointment_id)
        patient = self._repo.get_patient(appt.patient_id)
        doctor = self._repo.get_doctor(appt.doctor_id)

        strategy = get_billing_strategy(patient.patient_type)
        final_amount = strategy.calculate_fee(doctor.consultation_fee)

        invoice = Invoice(
            consultation_id=consultation_id,
            base_amount=doctor.consultation_fee,
            final_amount=final_amount,
            strategy_name=strategy.name(),
            status="PENDING",
        )
        return self._repo.add_invoice(invoice)

    def pay_invoice(self, invoice_id: int) -> Invoice:
        invoice = self._repo.get_invoice(invoice_id)
        if invoice is None:
            raise ValueError(f"Invoice {invoice_id} not found")
        if invoice.status == "PAID":
            raise ValueError(f"Invoice {invoice_id} is already paid")

        result = self._payment_processor.charge(invoice.final_amount, f"INV-{invoice_id}")
        if not result.success or not result.transaction_id:
            raise RuntimeError(f"Payment failed: {result.message}")

        self._repo.mark_invoice_paid(invoice_id, result.transaction_id)
        invoice.status = "PAID"
        invoice.transaction_id = result.transaction_id
        return invoice

    def list_invoices(self) -> list[Invoice]:
        return self._repo.list_invoices()
