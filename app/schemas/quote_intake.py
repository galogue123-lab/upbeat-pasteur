"""Quote intake schemas."""
from decimal import Decimal
from pydantic import BaseModel, EmailStr


class IntakeLineItem(BaseModel):
    """Line item for intake."""
    description: str
    quantity: float = 1.0
    unit: str | None = None
    unit_price: Decimal
    category: str | None = None


class QuoteIntakeRequest(BaseModel):
    """Schema for quote intake from field."""
    # Client data
    client_name: str
    client_phone: str | None = None
    client_email: EmailStr | None = None
    
    # Site data
    site_address: str
    site_city: str | None = None
    site_postal_code: str | None = None
    site_access_notes: str | None = None
    
    # Quote data
    scope_summary: str | None = None
    line_items: list[IntakeLineItem]
    photo_urls: list[str] = []


class QuoteIntakeResponse(BaseModel):
    """Response for quote intake."""
    quote_id: int
    quote_number: str
    client_id: int
    site_id: int
    message: str
