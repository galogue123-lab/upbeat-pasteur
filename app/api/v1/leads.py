"""Lead API routes."""
from fastapi import APIRouter, HTTPException, status
from sqlmodel import select

from app.api.deps import SessionDep, CurrentUser
from app.core.rbac import UserRole, requires_role
from app.models.lead import Lead
from app.schemas.lead import LeadCreate, LeadRead, LeadUpdate

router = APIRouter()


@router.post("/", response_model=LeadRead, status_code=status.HTTP_201_CREATED)
@requires_role(UserRole.ADMIN, UserRole.ESTIMATOR)
def create_lead(lead: LeadCreate, session: SessionDep, current_user: CurrentUser) -> Lead:
    """
    Create a new lead.
    
    Args:
        lead: Lead data
        session: Database session
        
    Returns:
        Lead: Created lead
    """
    db_lead = Lead(**lead.model_dump())
    session.add(db_lead)
    session.commit()
    session.refresh(db_lead)
    return db_lead


@router.get("/", response_model=list[LeadRead])
@requires_role(UserRole.ADMIN, UserRole.ESTIMATOR, UserRole.OPS, UserRole.VIEWER)
def list_leads(session: SessionDep, current_user: CurrentUser, skip: int = 0, limit: int = 100) -> list[Lead]:
    """
    List all leads.
    
    Args:
        session: Database session
        skip: Number of records to skip
        limit: Maximum number of records to return
        
    Returns:
        list[Lead]: List of leads
    """
    leads = session.exec(select(Lead).offset(skip).limit(limit)).all()
    return list(leads)


@router.get("/{lead_id}", response_model=LeadRead)
@requires_role(UserRole.ADMIN, UserRole.ESTIMATOR, UserRole.OPS, UserRole.VIEWER)
def get_lead(lead_id: int, session: SessionDep, current_user: CurrentUser) -> Lead:
    """
    Get a lead by ID.
    
    Args:
        lead_id: Lead ID
        session: Database session
        
    Returns:
        Lead: Lead object
    """
    lead = session.get(Lead, lead_id)
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found"
        )
    return lead


@router.put("/{lead_id}", response_model=LeadRead)
@requires_role(UserRole.ADMIN, UserRole.ESTIMATOR)
def update_lead(lead_id: int, lead_update: LeadUpdate, session: SessionDep, current_user: CurrentUser) -> Lead:
    """
    Update a lead.
    
    Args:
        lead_id: Lead ID
        lead_update: Updated lead data
        session: Database session
        
    Returns:
        Lead: Updated lead
    """
    db_lead = session.get(Lead, lead_id)
    if not db_lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found"
        )
    
    # Update fields
    update_data = lead_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_lead, field, value)
    
    from datetime import datetime
    db_lead.updated_at = datetime.utcnow()
    
    session.add(db_lead)
    session.commit()
    session.refresh(db_lead)
    return db_lead


@router.delete("/{lead_id}", status_code=status.HTTP_204_NO_CONTENT)
@requires_role(UserRole.ADMIN)
def delete_lead(lead_id: int, session: SessionDep, current_user: CurrentUser) -> None:
    """
    Delete a lead.
    
    Args:
        lead_id: Lead ID
        session: Database session
    """
    lead = session.get(Lead, lead_id)
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found"
        )
    
    session.delete(lead)
    session.commit()
