"""Quote API routes."""
from fastapi import APIRouter, HTTPException, status
from sqlmodel import select

from app.api.deps import SessionDep, CurrentUser
from app.core.rbac import UserRole, requires_role
from app.models.quote import Quote
from app.schemas.quote import QuoteCreate, QuoteRead, QuoteUpdate

router = APIRouter()


@router.post("/", response_model=QuoteRead, status_code=status.HTTP_201_CREATED)
@requires_role(UserRole.ADMIN, UserRole.ESTIMATOR)
def create_quote(quote: QuoteCreate, session: SessionDep, current_user: CurrentUser) -> Quote:
    """
    Create a new quote.
    
    Args:
        quote: Quote data
        session: Database session
        
    Returns:
        Quote: Created quote
    """
    # Check if quote number already exists
    existing_quote = session.exec(
        select(Quote).where(Quote.quote_number == quote.quote_number)
    ).first()
    if existing_quote:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Quote number already exists"
        )
    
    db_quote = Quote(**quote.model_dump())
    session.add(db_quote)
    session.commit()
    session.refresh(db_quote)
    return db_quote


@router.get("/", response_model=list[QuoteRead])
@requires_role(UserRole.ADMIN, UserRole.ESTIMATOR, UserRole.FINANCE, UserRole.VIEWER)
def list_quotes(session: SessionDep, current_user: CurrentUser, skip: int = 0, limit: int = 100) -> list[Quote]:
    """
    List all quotes.
    
    Args:
        session: Database session
        skip: Number of records to skip
        limit: Maximum number of records to return
        
    Returns:
        list[Quote]: List of quotes
    """
    quotes = session.exec(select(Quote).offset(skip).limit(limit)).all()
    return list(quotes)


@router.get("/{quote_id}", response_model=QuoteRead)
@requires_role(UserRole.ADMIN, UserRole.ESTIMATOR, UserRole.FINANCE, UserRole.VIEWER)
def get_quote(quote_id: int, session: SessionDep, current_user: CurrentUser) -> Quote:
    """
    Get a quote by ID.
    
    Args:
        quote_id: Quote ID
        session: Database session
        
    Returns:
        Quote: Quote object
    """
    quote = session.get(Quote, quote_id)
    if not quote:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Quote not found"
        )
    return quote


@router.put("/{quote_id}", response_model=QuoteRead)
@requires_role(UserRole.ADMIN, UserRole.ESTIMATOR)
def update_quote(quote_id: int, quote_update: QuoteUpdate, session: SessionDep, current_user: CurrentUser) -> Quote:
    """
    Update a quote.
    
    Args:
        quote_id: Quote ID
        quote_update: Updated quote data
        session: Database session
        
    Returns:
        Quote: Updated quote
    """
    db_quote = session.get(Quote, quote_id)
    if not db_quote:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Quote not found"
        )
    
    # Update fields
    update_data = quote_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_quote, field, value)
    
    from datetime import datetime
    db_quote.updated_at = datetime.utcnow()
    
    session.add(db_quote)
    session.commit()
    session.refresh(db_quote)
    return db_quote


@router.delete("/{quote_id}", status_code=status.HTTP_204_NO_CONTENT)
@requires_role(UserRole.ADMIN)
def delete_quote(quote_id: int, session: SessionDep, current_user: CurrentUser) -> None:
    """
    Delete a quote.
    
    Args:
        quote_id: Quote ID
        session: Database session
    """
    quote = session.get(Quote, quote_id)
    if not quote:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Quote not found"
        )
    
    session.delete(quote)
    session.commit()
