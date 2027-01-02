from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Invoice


class InvoiceRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, invoice: Invoice) -> Invoice:
        self.db.add(invoice)
        self.db.flush()
        return invoice

    def get_by_id(self, invoice_id: int) -> Optional[Invoice]:
        return self.db.get(Invoice, invoice_id)

    def get_for_update(self, invoice_id: int) -> Optional[Invoice]:
        """Lock the row until commit, so two payments cannot use one balance.

        PostgreSQL runs SELECT ... FOR UPDATE. SQLite ignores the lock.
        """
        query = (
            select(Invoice)
            .where(Invoice.id == invoice_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
        return self.db.scalar(query)

    def update(self, invoice: Invoice, changes: dict) -> Invoice:
        for field, value in changes.items():
            setattr(invoice, field, value)
        self.db.flush()
        return invoice
