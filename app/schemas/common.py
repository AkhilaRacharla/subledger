"""Validation shared by all the schemas."""

from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field


class RequestModel(BaseModel):
    """Base for input: trims spaces and rejects unknown fields."""

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")


class ResponseModel(BaseModel):
    """Base for output: can be built straight from a SQLAlchemy model."""

    model_config = ConfigDict(from_attributes=True)


# Reusable types. In Java these would be annotations repeated on each field.
NO_SPECIAL = r"^[^<>{}\[\]\\;`\x00-\x1f]*$"

Id = Annotated[int, Field(gt=0, le=2_147_483_647)]
Name = Annotated[str, Field(min_length=2, max_length=100, pattern=NO_SPECIAL)]
CompanyName = Annotated[str, Field(min_length=2, max_length=150, pattern=NO_SPECIAL)]
Description = Annotated[str, Field(max_length=500, pattern=NO_SPECIAL)]
Money = Annotated[Decimal, Field(gt=0, max_digits=12, decimal_places=2)]
Currency = Annotated[str, Field(pattern=r"^[A-Z]{3}$", examples=["INR"])]
