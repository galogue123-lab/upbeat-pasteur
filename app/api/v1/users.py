"""User API routes."""
from fastapi import APIRouter, HTTPException, status
from sqlmodel import select

from app.api.deps import SessionDep, CurrentUser
from app.core.security import hash_password
from app.core.rbac import UserRole, requires_role
from app.models.user import User
from app.schemas.user import UserCreate, UserRead, UserUpdate

router = APIRouter()


@router.post("/", response_model=UserRead, status_code=status.HTTP_201_CREATED)
@requires_role(UserRole.ADMIN)
def create_user(user: UserCreate, session: SessionDep, current_user: CurrentUser) -> User:
    """
    Create a new user. Admin only.
    
    Args:
        user: User data
        session: Database session
        current_user: Current authenticated user
        
    Returns:
        User: Created user
    """
    # Check if user with email already exists
    existing_user = session.exec(select(User).where(User.email == user.email)).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Hash password
    db_user = User(
        email=user.email,
        full_name=user.full_name,
        hashed_password=hash_password(user.password),
        role=user.role,
    )
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user


@router.get("/", response_model=list[UserRead])
@requires_role(UserRole.ADMIN)
def list_users(session: SessionDep, current_user: CurrentUser, skip: int = 0, limit: int = 100) -> list[User]:
    """
    List all users. Admin only.
    
    Args:
        session: Database session
        current_user: Current authenticated user
        skip: Number of records to skip
        limit: Maximum number of records to return
        
    Returns:
        list[User]: List of users
    """
    users = session.exec(select(User).offset(skip).limit(limit)).all()
    return list(users)


@router.get("/{user_id}", response_model=UserRead)
@requires_role(UserRole.ADMIN)
def get_user(user_id: int, session: SessionDep, current_user: CurrentUser) -> User:
    """
    Get a user by ID. Admin only.
    
    Args:
        user_id: User ID
        session: Database session
        current_user: Current authenticated user
        
    Returns:
        User: User object
    """
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user


@router.put("/{user_id}", response_model=UserRead)
@requires_role(UserRole.ADMIN)
def update_user(user_id: int, user_update: UserUpdate, session: SessionDep, current_user: CurrentUser) -> User:
    """
    Update a user. Admin only.
    
    Args:
        user_id: User ID
        user_update: Updated user data
        session: Database session
        current_user: Current authenticated user
        
    Returns:
        User: Updated user
    """
    db_user = session.get(User, user_id)
    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Update fields
    update_data = user_update.model_dump(exclude_unset=True)
    if "password" in update_data:
        update_data["hashed_password"] = hash_password(update_data.pop("password"))
    
    for field, value in update_data.items():
        setattr(db_user, field, value)
    
    from datetime import datetime
    db_user.updated_at = datetime.utcnow()
    
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
@requires_role(UserRole.ADMIN)
def delete_user(user_id: int, session: SessionDep, current_user: CurrentUser) -> None:
    """
    Delete a user. Admin only.
    
    Args:
        user_id: User ID
        session: Database session
        current_user: Current authenticated user
    """
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    session.delete(user)
    session.commit()
