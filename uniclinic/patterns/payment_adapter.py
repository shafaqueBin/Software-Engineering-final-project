"""Adapter pattern wrapping an external payment SDK behind a clean domain interface."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional
import uuid


@dataclass
class PaymentResult:
    """Normalized payment outcome returned to BillingService."""

    success: bool
    transaction_id: Optional[str]
    message: str


class PaymentProcessor(ABC):
    """Target interface expected by UniClinic billing services."""

    @abstractmethod
    def charge(self, amount: float, reference: str) -> PaymentResult:
        """Charge the given dollar amount and return a PaymentResult."""


class ExternalPaymentSDK:
    """Simulated third-party payment SDK expecting integer cents and returning raw dicts."""

    def submit_transaction(self, cents: int, ref_code: str) -> dict:
        if cents <= 0:
            return {"ok": False, "txn_id": None, "status": "invalid_amount"}
        return {
            "ok": True,
            "txn_id": f"EXT-{uuid.uuid4().hex[:8].upper()}",
            "status": "settled",
            "ref": ref_code,
        }


class PaymentGatewayAdapter(PaymentProcessor):
    """Adapts ExternalPaymentSDK to the PaymentProcessor interface."""

    def __init__(self, sdk: Optional[ExternalPaymentSDK] = None) -> None:
        self._sdk = sdk or ExternalPaymentSDK()

    def charge(self, amount: float, reference: str) -> PaymentResult:
        cents = int(round(amount * 100))
        response = self._sdk.submit_transaction(cents=cents, ref_code=reference)
        return PaymentResult(
            success=bool(response.get("ok")),
            transaction_id=response.get("txn_id"),
            message=str(response.get("status", "unknown")),
        )
