from datetime import datetime
from decimal import Decimal
from typing import Annotated, Optional

from pydantic import Field, model_validator

from app.models.enums import InvoiceStatus, PaymentStatus
from app.schemas.common import (
    NO_SPECIAL,
    Currency,
    Id,
    Money,
    RequestModel,
    ResponseModel,
)


class PaymentRecord(RequestModel):
    invoice_id: Id
    amount: Money
    currency: Currency
    status: PaymentStatus
    provider_reference: Optional[
        Annotated[str, Field(min_length=1, max_length=100, pattern=r"^[A-Za-z0-9_\-]+$")]
    ] = None
    failure_reason: Optional[
        Annotated[str, Field(min_length=1, max_length=255, pattern=NO_SPECIAL)]
    ] = None

    @model_validator(mode="after")
    def check_failure_reason(self):
        if self.status == PaymentStatus.FAILED and not self.failure_reason:
            raise ValueError("failure_reason is required when status is failed")
        if self.status == PaymentStatus.SUCCESS and self.failure_reason:
            raise ValueError("failure_reason is only allowed when status is failed")
        return self


class PaymentResponse(ResponseModel):
    id: int
    invoice_id: int
    amount: Decimal
    currency: str
    status: PaymentStatus
    provider_reference: Optional[str]
    failure_reason: Optional[str]
    created_at: datetime


class PaymentResult(ResponseModel):
    """The payment attempt, plus what it did to the invoice."""

    payment: PaymentResponse
    invoice_status: InvoiceStatus
    amount_paid: Decimal
    amount_remaining: Decimal
