# UniClinic — Design Patterns & UML Class Diagram

## 1. UML Class Diagram

```mermaid
classDiagram
    direction TB

    class Patient {
        +int id
        +str name
        +str university_id
        +str patient_type
        +str email
        +str phone
    }

    class Doctor {
        +int id
        +str name
        +str specialization
        +float consultation_fee
    }

    class Appointment {
        +int id
        +int patient_id
        +int doctor_id
        +str date
        +str time_slot
        +str status
    }

    class Consultation {
        +int id
        +int appointment_id
        +str diagnosis
        +str prescription
        +str notes
    }

    class Invoice {
        +int id
        +int consultation_id
        +float base_amount
        +float final_amount
        +str strategy_name
        +str status
        +str transaction_id
    }

    class BillingStrategy {
        <<interface>>
        +calculate_fee(base_fee: float) float
        +name() str
    }
    class StandardBillingStrategy {
        +calculate_fee(base_fee: float) float
        +name() str
    }
    class StudentDiscountStrategy {
        +calculate_fee(base_fee: float) float
        +name() str
    }
    class InsuranceBillingStrategy {
        +calculate_fee(base_fee: float) float
        +name() str
    }

    class PaymentProcessor {
        <<interface>>
        +charge(amount: float, reference: str) PaymentResult
    }
    class ExternalPaymentSDK {
        +submit_transaction(cents: int, ref_code: str) dict
    }
    class PaymentGatewayAdapter {
        -sdk: ExternalPaymentSDK
        +charge(amount: float, reference: str) PaymentResult
    }

    class Notifier {
        <<interface>>
        +send(recipient: str, message: str) bool
    }
    class EmailNotifier {
        +send(recipient: str, message: str) bool
    }
    class SMSNotifier {
        +send(recipient: str, message: str) bool
    }
    class NotificationFactory {
        +create_notifier(channel: str) Notifier
    }

    class AppointmentEventBus {
        -listeners: list
        +subscribe(listener)
        +publish(event_type: str, payload: dict)
    }

    BillingStrategy <|.. StandardBillingStrategy
    BillingStrategy <|.. StudentDiscountStrategy
    BillingStrategy <|.. InsuranceBillingStrategy

    PaymentProcessor <|.. PaymentGatewayAdapter
    PaymentGatewayAdapter --> ExternalPaymentSDK

    Notifier <|.. EmailNotifier
    Notifier <|.. SMSNotifier
    NotificationFactory ..> Notifier : creates

    Appointment --> Patient
    Appointment --> Doctor
    Consultation --> Appointment
    Invoice --> Consultation
```

---

## 2. Design Patterns Applied

### Pattern 1: Strategy Pattern (Behavioral)
- **Where:** `uniclinic/patterns/billing_strategy.py` (`BillingStrategy`, `StandardBillingStrategy`, `StudentDiscountStrategy`, `InsuranceBillingStrategy`)
- **Problem it solves:** Clinic consultation fees vary by patient category (regular, university student 30% discount, insured 80% coverage). Hardcoding `if/elif` discount branches inside `BillingService` makes adding new fee rules (e.g., senior citizen discount or holiday waiver) invasive and error-prone.
- **Alternative rejected:** Putting a large `if/elif patient_type == ...` block inside `BillingService.generate_invoice()`. Rejected because it violates the Open/Closed Principle and forces unit tests for billing to test every branch in one monolithic method.

### Pattern 2: Factory Method Pattern (Creational)
- **Where:** `uniclinic/patterns/notification_factory.py` (`NotificationFactory`, `EmailNotifier`, `SMSNotifier`)
- **Problem it solves:** Decouples notification creation from business services (`AppointmentService`, `BillingService`). Services request a channel by name (`"email"` or `"sms"`) without knowing concrete constructor details.
- **Alternative rejected:** Direct instantiation (`EmailNotifier()` or `SMSNotifier()`) inside service methods. Rejected because it tightly couples services to concrete transport classes and makes swapping or mocking channels harder.

### Pattern 3: Adapter Pattern (Structural)
- **Where:** `uniclinic/patterns/payment_adapter.py` (`PaymentProcessor`, `PaymentGatewayAdapter`, `ExternalPaymentSDK`)
- **Problem it solves:** The third-party payment SDK expects amounts in integer cents (`submit_transaction(cents, ref_code)`) and returns raw dictionaries, whereas our `BillingService` expects a clean domain interface `charge(amount: float, reference: str) -> PaymentResult`.
- **Alternative rejected:** Calling `ExternalPaymentSDK` directly from `BillingService` and doing cent conversion and dict parsing inside billing logic. Rejected because any change to the payment provider's API would break core billing logic.

### Pattern 4: Observer Pattern (Behavioral — Bonus)
- **Where:** `uniclinic/patterns/event_bus.py` (`AppointmentEventBus`)
- **Problem it solves:** When an appointment is booked or cancelled, multiple side effects occur (sending a notification, recording an audit log). An event bus decouples `AppointmentService` from those side effects.
- **Alternative rejected:** Calling notification and logging functions directly inside `AppointmentService.book_appointment()`. Rejected because it bloats the scheduling service with cross-cutting concerns.
