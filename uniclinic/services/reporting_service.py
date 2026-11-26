"""Module 5: Notifications & Reporting Service."""

from uniclinic.patterns.notification_factory import NotificationFactory


class ReportingService:
    """Handles notification dispatch and daily clinic summary reporting."""

    def __init__(self, repo) -> None:
        self._repo = repo

    def notify(self, channel: str, recipient: str, message: str) -> bool:
        notifier = NotificationFactory.create_notifier(channel)
        sent = notifier.send(recipient, message)
        if sent:
            self._repo.log_notification(channel, recipient, message)
        return sent

    def handle_appointment_event(self, event_type: str, payload: dict) -> None:
        if event_type == "APPOINTMENT_BOOKED":
            recipient = payload.get("patient_email", "")
            msg = (
                f"Confirmed: Appointment #{payload.get('appointment_id')} with "
                f"{payload.get('doctor_name')} on {payload.get('date')} at {payload.get('time_slot')}."
            )
            if recipient:
                self.notify("email", recipient, msg)

    def daily_summary(self) -> dict:
        appointments = self._repo.list_appointments()
        invoices = self._repo.list_invoices()
        completed = sum(1 for a in appointments if a.status == "COMPLETED")
        cancelled = sum(1 for a in appointments if a.status == "CANCELLED")
        collected = round(sum(i.final_amount for i in invoices if i.status == "PAID"), 2)
        pending = round(sum(i.final_amount for i in invoices if i.status == "PENDING"), 2)
        return {
            "total_appointments": len(appointments),
            "completed_appointments": completed,
            "cancelled_appointments": cancelled,
            "collected_revenue": collected,
            "pending_revenue": pending,
        }

    def list_notifications(self) -> list[dict]:
        return self._repo.list_notifications()
