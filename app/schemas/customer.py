from datetime import datetime
from typing import Optional

from pydantic import EmailStr, field_validator

from app.models.enums import CustomerStatus
from app.schemas.common import CompanyName, Name, RequestModel, ResponseModel


class CustomerCreate(RequestModel):
    name: Name
    email: EmailStr
    company_name: Optional[CompanyName] = None

    @field_validator("email")
    @classmethod
    def lowercase_email(cls, value):
        # So Ravi@x.com and ravi@x.com count as the same customer.
        return value.lower()


class CustomerResponse(ResponseModel):
    id: int
    name: str
    email: str
    company_name: Optional[str]
    status: CustomerStatus
    created_at: datetime
