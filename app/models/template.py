"""Template model."""
from datetime import datetime
from typing import Optional
from sqlmodel import Field, SQLModel


class Template(SQLModel, table=True):
    """Template model for document templates."""
    
    __tablename__ = "templates"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=255)
    type: str = Field(max_length=50)  # quote, contract, change_order, completion_certificate, email
    version: str = Field(max_length=50)
    active: bool = Field(default=True)
    body: str = Field()  # Jinja2 or similar template text
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
