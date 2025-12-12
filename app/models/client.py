"""Client model."""
from datetime import datetime
from typing import Optional
from sqlmodel import Field, SQLModel, Relationship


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
    sites: list["Site"] = Relationship(back_populates="client")  # noqa: F821
    leads: list["Lead"] = Relationship(back_populates="client")  # noqa: F821
    quotes: list["Quote"] = Relationship(back_populates="client")  # noqa: F821
