"""Job model."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from app.models.expense import Expense
    from app.models.job_cost import JobCost
    from app.models.quote import Quote


class Job(SQLModel, table=True):
    """Job model for job management."""

    __tablename__ = "jobs"

    id: Optional[int] = Field(default=None, primary_key=True)
    quote_id: Optional[int] = Field(default=None, foreign_key="quotes.id", index=True)
    job_number: str = Field(
        unique=True, index=True, max_length=50
    )  # e.g., EB-J-2025-0001
    status: str = Field(
        default="scheduled", max_length=50
    )  # scheduled, in_progress, on_hold, completed, cancelled
    scheduled_start: Optional[datetime] = Field(default=None)
    scheduled_end: Optional[datetime] = Field(default=None)
    actual_start: Optional[datetime] = Field(default=None)
    actual_end: Optional[datetime] = Field(default=None)
    assigned_to: Optional[str] = Field(
        default=None, max_length=255
    )  # Later: FK to user/crew table
    internal_notes: Optional[str] = Field(default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    quote: Optional[Quote] = Relationship(back_populates="jobs")
    costs: list[JobCost] = Relationship(back_populates="job")
    expenses: list[Expense] = Relationship(back_populates="job")
