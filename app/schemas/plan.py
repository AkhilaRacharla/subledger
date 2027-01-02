from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import model_validator

from app.models.enums import BillingCycle, PlanStatus
from app.schemas.common import (
    Currency,
    Description,
    Money,
    Name,
    RequestModel,
    ResponseModel,
)


class PlanCreate(RequestModel):
    name: Name
    description: Optional[Description] = None
    billing_cycle: BillingCycle
    price: Money
    currency: Currency


class PlanUpdate(RequestModel):
    """PATCH: send only the fields you want to change."""

    name: Optional[Name] = None
    description: Optional[Description] = None
    price: Optional[Money] = None
    status: Optional[PlanStatus] = None

    @model_validator(mode="after")
    def check_changes(self):
        if not self.model_fields_set:
            raise ValueError("Send at least one field to update")
        for field in ("name", "price", "status"):
            if field in self.model_fields_set and getattr(self, field) is None:
                raise ValueError(f"{field} cannot be null")
        return self


class PlanResponse(ResponseModel):
    id: int
    name: str
    description: Optional[str]
    billing_cycle: BillingCycle
    price: Decimal
    currency: str
    status: PlanStatus
    created_at: datetime
    updated_at: datetime
