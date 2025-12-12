"""Client schemas."""
from datetime import datetime
from pydantic import BaseModel, EmailStr


class ClientBase(BaseModel):
    """Base client schema."""
    name: str
    phone: str | None = None
    email: EmailStr | None = None
    primary_address: str | None = None
    notes: str | None = None


class ClientCreate(ClientBase):
    """Schema for creating a client."""
    pass


class ClientUpdate(BaseModel):
    """Schema for updating a client."""
    name: str | None = None
    phone: str | None = None
    email: EmailStr | None = None
    primary_address: str | None = None
    notes: str | None = None


class ClientRead(ClientBase):
    """Schema for reading a client."""
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True
