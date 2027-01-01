from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base
from app.models.enums import CustomerStatus, enum_column


class Customer(Base):
    __tablename__ = "customers"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(255), unique=True)
    company_name: Mapped[Optional[str]] = mapped_column(String(150))
    status: Mapped[CustomerStatus] = mapped_column(
        enum_column(CustomerStatus, "ck_customer_status"),
        default=CustomerStatus.ACTIVE,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    subscriptions: Mapped[list["Subscription"]] = relationship(
        back_populates="customer"
    )
    ledger_entries: Mapped[list["LedgerEntry"]] = relationship(
        back_populates="customer"
    )
