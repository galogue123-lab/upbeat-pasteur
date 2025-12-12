"""Lead model."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from app.models.client import Client
    from app.models.quote import Quote
    from app.models.site import Site


class Lead(SQLModel, table=True):
    """Lead model for lead tracking."""

    __tablename__ = "leads"

    id: Optional[int] = Field(default=None, primary_key=True)
    client_id: int = Field(foreign_key="clients.id", index=True)
    site_id: Optional[int] = Field(default=None, foreign_key="sites.id", index=True)
    source: Optional[str] = Field(
        default=None, max_length=100
    )  # google, realtor, parris_movers, referral
    status: str = Field(
        default="new", max_length=50
    )  # new, contacted, quoted, won, lost
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    client: Client = Relationship(back_populates="leads")
    site: Optional[Site] = Relationship(back_populates="leads")
    quotes: list[Quote] = Relationship(back_populates="lead")
