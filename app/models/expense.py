"""Expense model."""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import TYPE_CHECKING, Optional

from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from app.models.job import Job


class Expense(SQLModel, table=True):
    """Expense model for financial tracking."""

    __tablename__ = "expenses"

    id: Optional[int] = Field(default=None, primary_key=True)
    job_id: Optional[int] = Field(
        default=None, foreign_key="jobs.id", index=True
    )  # Nullable for general overhead
    category: str = Field(
        max_length=100
    )  # insurance, fuel, tools, marketing, admin, other
    vendor: Optional[str] = Field(default=None, max_length=255)
    amount: Decimal = Field(max_digits=12, decimal_places=2)
    date: date = Field(default_factory=date.today)
    paid_from_account: Optional[str] = Field(default=None, max_length=100)
    receipt_link: Optional[str] = Field(default=None, max_length=500)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    job: Optional[Job] = Relationship(back_populates="expenses")
