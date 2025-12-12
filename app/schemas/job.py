"""Job schemas."""
from datetime import datetime
from pydantic import BaseModel


class JobBase(BaseModel):
    """Base job schema."""
    quote_id: int | None = None
    job_number: str
    status: str = "scheduled"
    scheduled_start: datetime | None = None
    scheduled_end: datetime | None = None
    assigned_to: str | None = None
    internal_notes: str | None = None


class JobCreate(JobBase):
    """Schema for creating a job."""
    pass


class JobUpdate(BaseModel):
    """Schema for updating a job."""
    status: str | None = None
    scheduled_start: datetime | None = None
    scheduled_end: datetime | None = None
    actual_start: datetime | None = None
    actual_end: datetime | None = None
    assigned_to: str | None = None
    internal_notes: str | None = None


class JobRead(JobBase):
    """Schema for reading a job."""
    id: int
    actual_start: datetime | None
    actual_end: datetime | None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True
