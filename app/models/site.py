"""Site model."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from app.models.client import Client
    from app.models.lead import Lead
    from app.models.quote import Quote


class Site(SQLModel, table=True):
    """Site model for location management."""

    __tablename__ = "sites"

    id: Optional[int] = Field(default=None, primary_key=True)
    client_id: int = Field(foreign_key="clients.id", index=True)
    address: str = Field(max_length=500)
    city: Optional[str] = Field(default=None, max_length=100)
    postal_code: Optional[str] = Field(default=None, max_length=20)
    access_notes: Optional[str] = Field(default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    client: Client = Relationship(back_populates="sites")
    leads: list[Lead] = Relationship(back_populates="site")
    quotes: list[Quote] = Relationship(back_populates="site")
