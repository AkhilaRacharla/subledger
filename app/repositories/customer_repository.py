from collections.abc import Sequence
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Customer


class CustomerRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, customer: Customer) -> Customer:
        self.db.add(customer)
        self.db.flush()
        return customer

    def get_by_id(self, customer_id: int) -> Optional[Customer]:
        return self.db.get(Customer, customer_id)

    def get_by_email(self, email: str) -> Optional[Customer]:
        return self.db.scalar(select(Customer).where(Customer.email == email))

    def list(self, limit: int = 50, offset: int = 0) -> Sequence[Customer]:
        query = select(Customer).order_by(Customer.id).limit(limit).offset(offset)
        return self.db.scalars(query).all()
