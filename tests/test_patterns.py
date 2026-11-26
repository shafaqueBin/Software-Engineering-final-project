import unittest
from unittest.mock import MagicMock

from uniclinic.patterns.billing_strategy import (
    InsuranceBillingStrategy,
    StandardBillingStrategy,
    StudentDiscountStrategy,
    get_billing_strategy,
)
from uniclinic.patterns.event_bus import AppointmentEventBus
from uniclinic.patterns.notification_factory import (
    EmailNotifier,
    NotificationFactory,
    SMSNotifier,
)
from uniclinic.patterns.payment_adapter import ExternalPaymentSDK, PaymentGatewayAdapter


class TestBillingStrategies(unittest.TestCase):
    def test_standard_billing_returns_full_fee(self) -> None:
        strategy = StandardBillingStrategy()
        self.assertEqual(strategy.calculate_fee(100.0), 100.0)
        self.assertEqual(strategy.name(), "StandardBilling")

    def test_student_discount_applies_30_percent_off(self) -> None:
        strategy = StudentDiscountStrategy()
        self.assertEqual(strategy.calculate_fee(100.0), 70.0)
        self.assertEqual(strategy.name(), "StudentDiscount")

    def test_insurance_billing_applies_80_percent_coverage(self) -> None:
        strategy = InsuranceBillingStrategy()
        self.assertEqual(strategy.calculate_fee(100.0), 20.0)
        self.assertEqual(strategy.name(), "InsuranceCoverage")

    def test_negative_fee_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            StandardBillingStrategy().calculate_fee(-10.0)

    def test_get_billing_strategy_maps_patient_types(self) -> None:
        self.assertIsInstance(get_billing_strategy("student"), StudentDiscountStrategy)
        self.assertIsInstance(get_billing_strategy("insured"), InsuranceBillingStrategy)
        self.assertIsInstance(get_billing_strategy("staff"), StandardBillingStrategy)


class TestNotificationFactory(unittest.TestCase):
    def test_create_email_and_sms_notifiers(self) -> None:
        email = NotificationFactory.create_notifier("email")
        sms = NotificationFactory.create_notifier("sms")
        self.assertIsInstance(email, EmailNotifier)
        self.assertIsInstance(sms, SMSNotifier)
        self.assertTrue(email.send("a@univ.edu", "Booked"))
        self.assertTrue(sms.send("+8801700000000", "Booked"))

    def test_unknown_channel_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            NotificationFactory.create_notifier("pigeon")


class TestPaymentAdapter(unittest.TestCase):
    def test_adapter_converts_dollars_to_cents_for_external_sdk(self) -> None:
        mock_sdk = MagicMock(spec=ExternalPaymentSDK)
        mock_sdk.submit_transaction.return_value = {
            "ok": True,
            "txn_id": "TXN-999",
            "status": "settled",
        }
        adapter = PaymentGatewayAdapter(sdk=mock_sdk)
        result = adapter.charge(28.50, "INV-1")

        mock_sdk.submit_transaction.assert_called_once_with(cents=2850, ref_code="INV-1")
        self.assertTrue(result.success)
        self.assertEqual(result.transaction_id, "TXN-999")


class TestEventBus(unittest.TestCase):
    def test_event_bus_notifies_all_subscribers(self) -> None:
        bus = AppointmentEventBus()
        listener_a = MagicMock()
        listener_b = MagicMock()
        bus.subscribe(listener_a)
        bus.subscribe(listener_b)

        bus.publish("APPOINTMENT_BOOKED", {"appointment_id": 1})

        listener_a.assert_called_once_with("APPOINTMENT_BOOKED", {"appointment_id": 1})
        listener_b.assert_called_once_with("APPOINTMENT_BOOKED", {"appointment_id": 1})


if __name__ == "__main__":
    unittest.main()
