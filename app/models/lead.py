"""Lead model."""
from datetime import datetime
from typing import Optional
from sqlmodel import Field, SQLModel, Relationship


class Lead(SQLModel, table=True):
    """Lead model for lead tracking."""
    
    __tablename__ = "leads"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    client_id: int = Field(foreign_key="clients.id", index=True)
    site_id: Optional[int] = Field(default=None, foreign_key="sites.id", index=True)
    source: Optional[str] = Field(default=None, max_length=100)  # google, realtor, parris_movers, referral
    status: str = Field(default="new", max_length=50)  # new, contacted, quoted, won, lost
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationships
    client: "Client" = Relationship(back_populates="leads")  # noqa: F821
    site: Optional["Site"] = Relationship(back_populates="leads")  # noqa: F821
    quotes: list["Quote"] = Relationship(back_populates="lead")  # noqa: F821
