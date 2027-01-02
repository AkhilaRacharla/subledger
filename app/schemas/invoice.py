from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from pydantic import model_validator

from app.models.enums import InvoiceStatus
from app.schemas.common import Id, RequestModel, ResponseModel


class InvoiceGenerate(RequestModel):
    """No amount here on purpose: it always comes from the plan price."""

    subscription_id: Id
    period_start: Optional[date] = None
    period_end: Optional[date] = None

    @model_validator(mode="after")
    def check_period(self):
        if (self.period_start is None) != (self.period_end is None):
            raise ValueError("Send both period_start and period_end, or neither")
        if self.period_start and self.period_end <= self.period_start:
            raise ValueError("period_end must be after period_start")
        return self


class InvoiceResponse(ResponseModel):
    id: int
    subscription_id: int
    customer_id: int
    amount_due: Decimal
    amount_paid: Decimal
    currency: str
    status: InvoiceStatus
    period_start: date
    period_end: date
    due_date: date
    created_at: datetime
