"""Quote line item schemas."""
from decimal import Decimal
from pydantic import BaseModel


class QuoteLineItemBase(BaseModel):
    """Base quote line item schema."""
    description: str
    quantity: float = 1.0
    unit: str | None = None
    unit_price: Decimal
    line_total: Decimal
    category: str | None = None


class QuoteLineItemCreate(QuoteLineItemBase):
    """Schema for creating a quote line item."""
    pass


class QuoteLineItemUpdate(BaseModel):
    """Schema for updating a quote line item."""
    description: str | None = None
    quantity: float | None = None
    unit: str | None = None
    unit_price: Decimal | None = None
    line_total: Decimal | None = None
    category: str | None = None


class QuoteLineItemRead(QuoteLineItemBase):
    """Schema for reading a quote line item."""
    id: int
    quote_id: int
    
    class Config:
        from_attributes = True
