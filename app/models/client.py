"""Client model."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from app.models.lead import Lead
    from app.models.quote import Quote
    from app.models.site import Site


class Client(SQLModel, table=True):
    """Client model for customer management."""

    __tablename__ = "clients"

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=255)
    phone: Optional[str] = Field(default=None, max_length=50)
    email: Optional[str] = Field(default=None, max_length=255)
    primary_address: Optional[str] = Field(default=None, max_length=500)
    notes: Optional[str] = Field(default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    sites: list[Site] = Relationship(back_populates="client")
    leads: list[Lead] = Relationship(back_populates="client")
    quotes: list[Quote] = Relationship(back_populates="client")
