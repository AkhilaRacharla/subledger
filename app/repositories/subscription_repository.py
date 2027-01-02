from collections.abc import Sequence
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Subscription
from app.models.enums import SubscriptionStatus


class SubscriptionRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, subscription: Subscription) -> Subscription:
        self.db.add(subscription)
        self.db.flush()
        return subscription

    def get_by_id(self, subscription_id: int) -> Optional[Subscription]:
        return self.db.get(Subscription, subscription_id)

    def get_active(self, customer_id: int, plan_id: int) -> Optional[Subscription]:
        query = select(Subscription).where(
            Subscription.customer_id == customer_id,
            Subscription.plan_id == plan_id,
            Subscription.status == SubscriptionStatus.ACTIVE,
        )
        return self.db.scalar(query)

    def list(self, limit: int = 50, offset: int = 0) -> Sequence[Subscription]:
        query = (
            select(Subscription).order_by(Subscription.id).limit(limit).offset(offset)
        )
        return self.db.scalars(query).all()

    def update(self, subscription: Subscription, changes: dict) -> Subscription:
        for field, value in changes.items():
            setattr(subscription, field, value)
        self.db.flush()
        return subscription
