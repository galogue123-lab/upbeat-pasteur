"""Job cost model."""

from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from sqlmodel import Field, Relationship, SQLModel


class JobCost(SQLModel, table=True):
    """Job cost model for tracking job expenses."""

    __tablename__ = "job_costs"

    id: Optional[int] = Field(default=None, primary_key=True)
    job_id: int = Field(foreign_key="jobs.id", index=True)
    cost_type: str = Field(
        max_length=50
    )  # material, labour, gas, dump, tool_rental, other
    description: Optional[str] = Field(default=None, max_length=500)
    amount: Decimal = Field(max_digits=12, decimal_places=2)
    vendor: Optional[str] = Field(default=None, max_length=255)
    receipt_link: Optional[str] = Field(default=None, max_length=500)
    cost_date: date = Field(default_factory=date.today)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    job: "Job" = Relationship(back_populates="costs")  # noqa: F821
