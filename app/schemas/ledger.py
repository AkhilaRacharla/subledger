from datetime import datetime
from decimal import Decimal
from typing import Optional

from app.models.enums import LedgerEntryType
from app.schemas.common import ResponseModel


class LedgerEntryResponse(ResponseModel):
    """Output only: clients can never create a ledger entry directly."""

    id: int
    customer_id: int
    invoice_id: int
    entry_type: LedgerEntryType
    amount: Decimal
    currency: str
    reference_id: str
    description: Optional[str]
    created_at: datetime
