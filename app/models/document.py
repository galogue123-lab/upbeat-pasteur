"""Document model."""
from datetime import datetime
from typing import Optional
from sqlmodel import Field, SQLModel


class Document(SQLModel, table=True):
    """Document model for file storage references."""
    
    __tablename__ = "documents"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    related_entity_type: str = Field(max_length=50)  # quote, job, client
    related_entity_id: int = Field(index=True)
    type: str = Field(max_length=100)  # quote_pdf, contract_pdf, signed_contract, photo, inspection_form
    storage_path: str = Field(max_length=500)
    created_by_user_id: Optional[int] = Field(default=None, foreign_key="users.id", index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
