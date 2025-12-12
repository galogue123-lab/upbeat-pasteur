"""Lead schemas."""
from datetime import datetime
from pydantic import BaseModel


class LeadBase(BaseModel):
    """Base lead schema."""
    client_id: int
    site_id: int | None = None
    source: str | None = None
    status: str = "new"


class LeadCreate(LeadBase):
    """Schema for creating a lead."""
    pass


class LeadUpdate(BaseModel):
    """Schema for updating a lead."""
    client_id: int | None = None
    site_id: int | None = None
    source: str | None = None
    status: str | None = None


class LeadRead(LeadBase):
    """Schema for reading a lead."""
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True
