"""Job API routes."""
from fastapi import APIRouter, HTTPException, status
from sqlmodel import select

from app.api.deps import SessionDep, CurrentUser
from app.core.rbac import UserRole, requires_role
from app.models.job import Job
from app.schemas.job import JobCreate, JobRead, JobUpdate

router = APIRouter()


@router.post("/", response_model=JobRead, status_code=status.HTTP_201_CREATED)
@requires_role(UserRole.ADMIN, UserRole.OPS)
def create_job(job: JobCreate, session: SessionDep, current_user: CurrentUser) -> Job:
    """
    Create a new job.
    
    Args:
        job: Job data
        session: Database session
        
    Returns:
        Job: Created job
    """
    # Check if job number already exists
    existing_job = session.exec(
        select(Job).where(Job.job_number == job.job_number)
    ).first()
    if existing_job:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Job number already exists"
        )
    
    db_job = Job(**job.model_dump())
    session.add(db_job)
    session.commit()
    session.refresh(db_job)
    return db_job


@router.get("/", response_model=list[JobRead])
@requires_role(UserRole.ADMIN, UserRole.OPS, UserRole.FINANCE, UserRole.VIEWER)
def list_jobs(session: SessionDep, current_user: CurrentUser, skip: int = 0, limit: int = 100) -> list[Job]:
    """
    List all jobs.
    
    Args:
        session: Database session
        skip: Number of records to skip
        limit: Maximum number of records to return
        
    Returns:
        list[Job]: List of jobs
    """
    jobs = session.exec(select(Job).offset(skip).limit(limit)).all()
    return list(jobs)


@router.get("/{job_id}", response_model=JobRead)
@requires_role(UserRole.ADMIN, UserRole.OPS, UserRole.FINANCE, UserRole.VIEWER)
def get_job(job_id: int, session: SessionDep, current_user: CurrentUser) -> Job:
    """
    Get a job by ID.
    
    Args:
        job_id: Job ID
        session: Database session
        
    Returns:
        Job: Job object
    """
    job = session.get(Job, job_id)
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    return job


@router.put("/{job_id}", response_model=JobRead)
@requires_role(UserRole.ADMIN, UserRole.OPS)
def update_job(job_id: int, job_update: JobUpdate, session: SessionDep, current_user: CurrentUser) -> Job:
    """
    Update a job.
    
    Args:
        job_id: Job ID
        job_update: Updated job data
        session: Database session
        
    Returns:
        Job: Updated job
    """
    db_job = session.get(Job, job_id)
    if not db_job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    # Update fields
    update_data = job_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_job, field, value)
    
    from datetime import datetime
    db_job.updated_at = datetime.utcnow()
    
    session.add(db_job)
    session.commit()
    session.refresh(db_job)
    return db_job


@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
@requires_role(UserRole.ADMIN)
def delete_job(job_id: int, session: SessionDep, current_user: CurrentUser) -> None:
    """
    Delete a job.
    
    Args:
        job_id: Job ID
        session: Database session
    """
    job = session.get(Job, job_id)
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    session.delete(job)
    session.commit()
