"""Site model."""
from datetime import datetime
from typing import Optional
from sqlmodel import Field, SQLModel, Relationship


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
    client: "Client" = Relationship(back_populates="sites")  # noqa: F821
    leads: list["Lead"] = Relationship(back_populates="site")  # noqa: F821
    quotes: list["Quote"] = Relationship(back_populates="site")  # noqa: F821
