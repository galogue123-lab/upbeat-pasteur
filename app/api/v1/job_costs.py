"""Job Cost nested API routes."""
from fastapi import APIRouter, HTTPException, status
from sqlmodel import select

from app.api.deps import SessionDep, CurrentUser
from app.core.rbac import UserRole, requires_role
from app.models.job import Job
from app.models.job_cost import JobCost
from app.schemas.job_cost import JobCostCreate, JobCostRead, JobCostUpdate

router = APIRouter()


@router.post("/{job_id}/costs", response_model=JobCostRead, status_code=status.HTTP_201_CREATED)
@requires_role(UserRole.ADMIN, UserRole.OPS, UserRole.FINANCE)
def create_job_cost(
    job_id: int,
    cost: JobCostCreate,
    session: SessionDep,
    current_user: CurrentUser
) -> JobCost:
    """
    Create a new job cost.
    
    Args:
        job_id: Job ID
        cost: Job cost data
        session: Database session
        current_user: Current authenticated user
        
    Returns:
        JobCost: Created job cost
    """
    # Verify job exists
    job = session.get(Job, job_id)
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    db_cost = JobCost(**cost.model_dump(), job_id=job_id)
    session.add(db_cost)
    session.commit()
    session.refresh(db_cost)
    return db_cost


@router.get("/{job_id}/costs", response_model=list[JobCostRead])
@requires_role(UserRole.ADMIN, UserRole.OPS, UserRole.FINANCE, UserRole.VIEWER)
def list_job_costs(
    job_id: int,
    session: SessionDep,
    current_user: CurrentUser
) -> list[JobCost]:
    """
    List all costs for a job.
    
    Args:
        job_id: Job ID
        session: Database session
        current_user: Current authenticated user
        
    Returns:
        list[JobCost]: List of job costs
    """
    # Verify job exists
    job = session.get(Job, job_id)
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    costs = session.exec(
        select(JobCost).where(JobCost.job_id == job_id)
    ).all()
    return list(costs)


@router.put("/{job_id}/costs/{cost_id}", response_model=JobCostRead)
@requires_role(UserRole.ADMIN, UserRole.OPS, UserRole.FINANCE)
def update_job_cost(
    job_id: int,
    cost_id: int,
    cost_update: JobCostUpdate,
    session: SessionDep,
    current_user: CurrentUser
) -> JobCost:
    """
    Update a job cost.
    
    Args:
        job_id: Job ID
        cost_id: Job cost ID
        cost_update: Updated job cost data
        session: Database session
        current_user: Current authenticated user
        
    Returns:
        JobCost: Updated job cost
    """
    db_cost = session.get(JobCost, cost_id)
    if not db_cost or db_cost.job_id != job_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job cost not found"
        )
    
    update_data = cost_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_cost, field, value)
    
    from datetime import datetime
    db_cost.updated_at = datetime.utcnow()
    
    session.add(db_cost)
    session.commit()
    session.refresh(db_cost)
    return db_cost


@router.delete("/{job_id}/costs/{cost_id}", status_code=status.HTTP_204_NO_CONTENT)
@requires_role(UserRole.ADMIN, UserRole.OPS, UserRole.FINANCE)
def delete_job_cost(
    job_id: int,
    cost_id: int,
    session: SessionDep,
    current_user: CurrentUser
) -> None:
    """
    Delete a job cost.
    
    Args:
        job_id: Job ID
        cost_id: Job cost ID
        session: Database session
        current_user: Current authenticated user
    """
    db_cost = session.get(JobCost, cost_id)
    if not db_cost or db_cost.job_id != job_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job cost not found"
        )
    
    session.delete(db_cost)
    session.commit()
