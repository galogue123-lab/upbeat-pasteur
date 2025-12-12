"""Template API routes."""
from fastapi import APIRouter, HTTPException, status
from sqlmodel import select

from app.api.deps import SessionDep, CurrentUser
from app.core.rbac import UserRole, requires_role
from app.models.template import Template
from app.schemas.template import TemplateCreate, TemplateRead, TemplateUpdate

router = APIRouter()


@router.post("/", response_model=TemplateRead, status_code=status.HTTP_201_CREATED)
@requires_role(UserRole.ADMIN)
def create_template(template: TemplateCreate, session: SessionDep, current_user: CurrentUser) -> Template:
    """
    Create a new template. Admin only.
    
    Args:
        template: Template data
        session: Database session
        current_user: Current authenticated user
        
    Returns:
        Template: Created template
    """
    db_template = Template(**template.model_dump())
    session.add(db_template)
    session.commit()
    session.refresh(db_template)
    return db_template


@router.get("/", response_model=list[TemplateRead])
@requires_role(UserRole.ADMIN, UserRole.ESTIMATOR, UserRole.OPS)
def list_templates(session: SessionDep, current_user: CurrentUser, skip: int = 0, limit: int = 100) -> list[Template]:
    """
    List all templates.
    
    Args:
        session: Database session
        current_user: Current authenticated user
        skip: Number of records to skip
        limit: Maximum number of records to return
        
    Returns:
        list[Template]: List of templates
    """
    templates = session.exec(select(Template).offset(skip).limit(limit)).all()
    return list(templates)


@router.get("/{template_id}", response_model=TemplateRead)
@requires_role(UserRole.ADMIN, UserRole.ESTIMATOR, UserRole.OPS)
def get_template(template_id: int, session: SessionDep, current_user: CurrentUser) -> Template:
    """
    Get a template by ID.
    
    Args:
        template_id: Template ID
        session: Database session
        current_user: Current authenticated user
        
    Returns:
        Template: Template object
    """
    template = session.get(Template, template_id)
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )
    return template


@router.put("/{template_id}", response_model=TemplateRead)
@requires_role(UserRole.ADMIN)
def update_template(template_id: int, template_update: TemplateUpdate, session: SessionDep, current_user: CurrentUser) -> Template:
    """
    Update a template. Admin only.
    
    Args:
        template_id: Template ID
        template_update: Updated template data
        session: Database session
        current_user: Current authenticated user
        
    Returns:
        Template: Updated template
    """
    db_template = session.get(Template, template_id)
    if not db_template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )
    
    update_data = template_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_template, field, value)
    
    from datetime import datetime
    db_template.updated_at = datetime.utcnow()
    
    session.add(db_template)
    session.commit()
    session.refresh(db_template)
    return db_template


@router.delete("/{template_id}", status_code=status.HTTP_204_NO_CONTENT)
@requires_role(UserRole.ADMIN)
def delete_template(template_id: int, session: SessionDep, current_user: CurrentUser) -> None:
    """
    Delete a template. Admin only.
    
    Args:
        template_id: Template ID
        session: Database session
        current_user: Current authenticated user
    """
    template = session.get(Template, template_id)
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )
    
    session.delete(template)
    session.commit()
