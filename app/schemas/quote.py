"""Quote schemas."""
from datetime import date, datetime
from decimal import Decimal
from pydantic import BaseModel


class QuoteBase(BaseModel):
    """Base quote schema."""
    client_id: int
    lead_id: int | None = None
    site_id: int | None = None
    quote_number: str
    status: str = "draft"
    valid_until: date | None = None
    subtotal: Decimal = Decimal("0.00")
    tax: Decimal = Decimal("0.00")
    total: Decimal = Decimal("0.00")
    internal_notes: str | None = None
    client_message: str | None = None


class QuoteCreate(QuoteBase):
    """Schema for creating a quote."""
    created_by_user_id: int | None = None


class QuoteUpdate(BaseModel):
    """Schema for updating a quote."""
    status: str | None = None
    valid_until: date | None = None
    subtotal: Decimal | None = None
    tax: Decimal | None = None
    total: Decimal | None = None
    internal_notes: str | None = None
    client_message: str | None = None


class QuoteRead(QuoteBase):
    """Schema for reading a quote."""
    id: int
    created_by_user_id: int | None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True
