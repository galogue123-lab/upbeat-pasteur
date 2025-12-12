"""Budget model."""
from datetime import datetime
from decimal import Decimal
from typing import Optional
from sqlmodel import Field, SQLModel


class Budget(SQLModel, table=True):
    """Budget model for budget planning."""
    
    __tablename__ = "budgets"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    year: int = Field(index=True)
    month: int = Field(index=True)  # 1-12
    category: str = Field(max_length=100)
    budget_amount: Decimal = Field(max_digits=12, decimal_places=2)
    created_at: datetime = Field(default_factory=datetime.utcnow)
