"""Quote Line Item nested API routes."""
from fastapi import APIRouter, HTTPException, status
from sqlmodel import select

from app.api.deps import SessionDep, CurrentUser
from app.core.rbac import UserRole, requires_role
from app.models.quote import Quote, QuoteLineItem
from app.schemas.quote_line_item import QuoteLineItemCreate, QuoteLineItemRead, QuoteLineItemUpdate

router = APIRouter()


@router.post("/{quote_id}/items", response_model=QuoteLineItemRead, status_code=status.HTTP_201_CREATED)
@requires_role(UserRole.ADMIN, UserRole.ESTIMATOR)
def create_quote_line_item(
    quote_id: int,
    item: QuoteLineItemCreate,
    session: SessionDep,
    current_user: CurrentUser
) -> QuoteLineItem:
    """
    Create a new quote line item.
    
    Args:
        quote_id: Quote ID
        item: Line item data
        session: Database session
        current_user: Current authenticated user
        
    Returns:
        QuoteLineItem: Created line item
    """
    # Verify quote exists
    quote = session.get(Quote, quote_id)
    if not quote:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Quote not found"
        )
    
    db_item = QuoteLineItem(**item.model_dump(), quote_id=quote_id)
    session.add(db_item)
    session.commit()
    session.refresh(db_item)
    return db_item


@router.get("/{quote_id}/items", response_model=list[QuoteLineItemRead])
@requires_role(UserRole.ADMIN, UserRole.ESTIMATOR, UserRole.FINANCE, UserRole.VIEWER)
def list_quote_line_items(
    quote_id: int,
    session: SessionDep,
    current_user: CurrentUser
) -> list[QuoteLineItem]:
    """
    List all line items for a quote.
    
    Args:
        quote_id: Quote ID
        session: Database session
        current_user: Current authenticated user
        
    Returns:
        list[QuoteLineItem]: List of line items
    """
    # Verify quote exists
    quote = session.get(Quote, quote_id)
    if not quote:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Quote not found"
        )
    
    items = session.exec(
        select(QuoteLineItem).where(QuoteLineItem.quote_id == quote_id)
    ).all()
    return list(items)


@router.put("/{quote_id}/items/{item_id}", response_model=QuoteLineItemRead)
@requires_role(UserRole.ADMIN, UserRole.ESTIMATOR)
def update_quote_line_item(
    quote_id: int,
    item_id: int,
    item_update: QuoteLineItemUpdate,
    session: SessionDep,
    current_user: CurrentUser
) -> QuoteLineItem:
    """
    Update a quote line item.
    
    Args:
        quote_id: Quote ID
        item_id: Line item ID
        item_update: Updated line item data
        session: Database session
        current_user: Current authenticated user
        
    Returns:
        QuoteLineItem: Updated line item
    """
    db_item = session.get(QuoteLineItem, item_id)
    if not db_item or db_item.quote_id != quote_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Quote line item not found"
        )
    
    update_data = item_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_item, field, value)
    
    session.add(db_item)
    session.commit()
    session.refresh(db_item)
    return db_item


@router.delete("/{quote_id}/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
@requires_role(UserRole.ADMIN, UserRole.ESTIMATOR)
def delete_quote_line_item(
    quote_id: int,
    item_id: int,
    session: SessionDep,
    current_user: CurrentUser
) -> None:
    """
    Delete a quote line item.
    
    Args:
        quote_id: Quote ID
        item_id: Line item ID
        session: Database session
        current_user: Current authenticated user
    """
    db_item = session.get(QuoteLineItem, item_id)
    if not db_item or db_item.quote_id != quote_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Quote line item not found"
        )
    
    session.delete(db_item)
    session.commit()
