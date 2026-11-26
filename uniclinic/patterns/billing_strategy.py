"""Strategy pattern for clinic consultation billing rules."""

from abc import ABC, abstractmethod

from uniclinic.config import INSURANCE_COVERAGE_RATE, STUDENT_DISCOUNT_RATE


def _validate_base_fee(base_fee: float) -> None:
    if base_fee < 0:
        raise ValueError("Base fee cannot be negative")


class BillingStrategy(ABC):
    """Abstract strategy for calculating consultation fees."""

    @abstractmethod
    def calculate_fee(self, base_fee: float) -> float:
        """Return the final payable fee given a base consultation fee."""

    @abstractmethod
    def name(self) -> str:
        """Return a human-readable identifier for this strategy."""


class StandardBillingStrategy(BillingStrategy):
    """Charges 100% of the base consultation fee."""

    def calculate_fee(self, base_fee: float) -> float:
        _validate_base_fee(base_fee)
        return round(base_fee, 2)

    def name(self) -> str:
        return "StandardBilling"


class StudentDiscountStrategy(BillingStrategy):
    """Applies the university student discount to the base consultation fee."""

    def calculate_fee(self, base_fee: float) -> float:
        _validate_base_fee(base_fee)
        return round(base_fee * (1.0 - STUDENT_DISCOUNT_RATE), 2)

    def name(self) -> str:
        return "StudentDiscount"


class InsuranceBillingStrategy(BillingStrategy):
    """Applies insurance coverage, leaving only the patient co-pay."""

    def calculate_fee(self, base_fee: float) -> float:
        _validate_base_fee(base_fee)
        return round(base_fee * (1.0 - INSURANCE_COVERAGE_RATE), 2)

    def name(self) -> str:
        return "InsuranceCoverage"


_STRATEGY_MAP = {
    "student": StudentDiscountStrategy,
    "insured": InsuranceBillingStrategy,
    "staff": StandardBillingStrategy,
    "external": StandardBillingStrategy,
}


def get_billing_strategy(patient_type: str) -> BillingStrategy:
    """Return the appropriate BillingStrategy instance for a patient type."""
    strategy_cls = _STRATEGY_MAP.get(patient_type.lower(), StandardBillingStrategy)
    return strategy_cls()
