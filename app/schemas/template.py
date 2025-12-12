"""Template schemas."""
from datetime import datetime
from pydantic import BaseModel


class TemplateBase(BaseModel):
    """Base template schema."""
    name: str
    type: str
    version: str
    active: bool = True
    body: str


class TemplateCreate(TemplateBase):
    """Schema for creating a template."""
    pass


class TemplateUpdate(BaseModel):
    """Schema for updating a template."""
    name: str | None = None
    type: str | None = None
    version: str | None = None
    active: bool | None = None
    body: str | None = None


class TemplateRead(TemplateBase):
    """Schema for reading a template."""
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True
