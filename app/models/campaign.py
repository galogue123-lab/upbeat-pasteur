"""Campaign model."""
from datetime import date, datetime
from typing import Optional
from sqlmodel import Field, SQLModel


class Campaign(SQLModel, table=True):
    """Campaign model for marketing campaign tracking."""
    
    __tablename__ = "campaigns"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=255)
    type: str = Field(max_length=50)  # flyer, google, realtor, mover, social
    start_date: Optional[date] = Field(default=None)
    end_date: Optional[date] = Field(default=None)
    notes: Optional[str] = Field(default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
