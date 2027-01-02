from datetime import date, datetime
from typing import Optional

from app.models.enums import SubscriptionStatus
from app.schemas.common import Id, RequestModel, ResponseModel


class SubscriptionCreate(RequestModel):
    customer_id: Id
    plan_id: Id
    start_date: Optional[date] = None  # the service uses today if this is empty


class SubscriptionResponse(ResponseModel):
    id: int
    customer_id: int
    plan_id: int
    status: SubscriptionStatus
    start_date: date
    current_period_start: date
    current_period_end: date
    cancelled_at: Optional[datetime]
