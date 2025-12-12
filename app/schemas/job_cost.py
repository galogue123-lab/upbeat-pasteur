"""Job cost schemas."""

from datetime import date
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel


class JobCostBase(BaseModel):
    """Base job cost schema."""

    type: str
    description: str | None = None
    amount: Decimal
    vendor: str | None = None
    receipt_link: str | None = None
    date: date


class JobCostCreate(JobCostBase):
    """Schema for creating a job cost."""

    pass


class JobCostUpdate(BaseModel):
    """Schema for updating a job cost."""

    type: str | None = None
    description: str | None = None
    amount: Decimal | None = None
    vendor: str | None = None
    receipt_link: str | None = None
    date: Optional[date] = None


class JobCostRead(JobCostBase):
    """Schema for reading a job cost."""

    id: int
    job_id: int

    class Config:
        from_attributes = True
