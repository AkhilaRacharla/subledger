from datetime import date, datetime
from typing import Optional

from sqlalchemy import DateTime, ForeignKey, Index, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base
from app.models.enums import SubscriptionStatus, enum_column


class Subscription(Base):
    __tablename__ = "subscriptions"
    __table_args__ = (
        # Unique only among active rows, so a customer can cancel and rejoin.
        Index(
            "uq_active_subscription",
            "customer_id",
            "plan_id",
            unique=True,
            postgresql_where=text("status = 'active'"),
            sqlite_where=text("status = 'active'"),
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"), index=True)
    plan_id: Mapped[int] = mapped_column(ForeignKey("plans.id"), index=True)
    status: Mapped[SubscriptionStatus] = mapped_column(
        enum_column(SubscriptionStatus, "ck_subscription_status"),
        default=SubscriptionStatus.ACTIVE,
    )
    start_date: Mapped[date]
    current_period_start: Mapped[date]
    current_period_end: Mapped[date]
    cancelled_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    customer: Mapped["Customer"] = relationship(back_populates="subscriptions")
    plan: Mapped["Plan"] = relationship(back_populates="subscriptions")
    invoices: Mapped[list["Invoice"]] = relationship(back_populates="subscription")
