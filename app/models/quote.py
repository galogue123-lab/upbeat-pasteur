"""Quote and QuoteLineItem models."""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import TYPE_CHECKING, Optional

from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from app.models.client import Client
    from app.models.job import Job
    from app.models.lead import Lead
    from app.models.site import Site


class Quote(SQLModel, table=True):
    """Quote model for quote management."""

    __tablename__ = "quotes"

    id: Optional[int] = Field(default=None, primary_key=True)
    lead_id: Optional[int] = Field(default=None, foreign_key="leads.id", index=True)
    client_id: int = Field(foreign_key="clients.id", index=True)
    site_id: Optional[int] = Field(default=None, foreign_key="sites.id", index=True)
    quote_number: str = Field(
        unique=True, index=True, max_length=50
    )  # e.g., EB-2025-0001
    status: str = Field(
        default="draft", max_length=50
    )  # draft, internal_review, ready_to_send, sent, accepted, rejected, expired
    valid_until: Optional[date] = Field(default=None)
    subtotal: Decimal = Field(default=Decimal("0.00"), max_digits=12, decimal_places=2)
    tax: Decimal = Field(default=Decimal("0.00"), max_digits=12, decimal_places=2)
    total: Decimal = Field(default=Decimal("0.00"), max_digits=12, decimal_places=2)
    internal_notes: Optional[str] = Field(default=None)
    client_message: Optional[str] = Field(default=None)
    created_by_user_id: Optional[int] = Field(
        default=None, foreign_key="users.id", index=True
    )
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    lead: Optional[Lead] = Relationship(back_populates="quotes")
    client: Client = Relationship(back_populates="quotes")
    site: Optional[Site] = Relationship(back_populates="quotes")
    line_items: list[QuoteLineItem] = Relationship(back_populates="quote")
    jobs: list[Job] = Relationship(back_populates="quote")


class QuoteLineItem(SQLModel, table=True):
    """Quote line item model for individual quote items."""

    __tablename__ = "quote_line_items"

    id: Optional[int] = Field(default=None, primary_key=True)
    quote_id: int = Field(foreign_key="quotes.id", index=True)
    description: str = Field(max_length=500)
    quantity: float = Field(default=1.0)
    unit: Optional[str] = Field(default=None, max_length=50)
    unit_price: Decimal = Field(max_digits=12, decimal_places=2)
    line_total: Decimal = Field(max_digits=12, decimal_places=2)
    category: Optional[str] = Field(
        default=None, max_length=50
    )  # labour, materials, disposal

    # Relationships
    quote: Quote = Relationship(back_populates="line_items")
