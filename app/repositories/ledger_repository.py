from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import LedgerEntry


class LedgerRepository:
    """Append-only: there is no update or delete method, on purpose."""

    def __init__(self, db: Session):
        self.db = db

    def add(self, entry: LedgerEntry) -> LedgerEntry:
        self.db.add(entry)
        self.db.flush()
        return entry

    def list_by_customer(
        self, customer_id: int, limit: int = 50, offset: int = 0
    ) -> Sequence[LedgerEntry]:
        query = (
            select(LedgerEntry)
            .where(LedgerEntry.customer_id == customer_id)
            .order_by(LedgerEntry.id)
            .limit(limit)
            .offset(offset)
        )
        return self.db.scalars(query).all()
