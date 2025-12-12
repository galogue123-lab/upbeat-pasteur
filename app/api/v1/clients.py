"""Client API routes."""
from fastapi import APIRouter, HTTPException, status
from sqlmodel import select

from app.api.deps import SessionDep, CurrentUser
from app.core.rbac import UserRole, requires_role
from app.models.client import Client
from app.schemas.client import ClientCreate, ClientRead, ClientUpdate

router = APIRouter()


@router.post("/", response_model=ClientRead, status_code=status.HTTP_201_CREATED)
@requires_role(UserRole.ADMIN, UserRole.OPS, UserRole.ESTIMATOR)
def create_client(client: ClientCreate, session: SessionDep, current_user: CurrentUser) -> Client:
    """
    Create a new client.
    
    Args:
        client: Client data
        session: Database session
        
    Returns:
        Client: Created client
    """
    db_client = Client(**client.model_dump())
    session.add(db_client)
    session.commit()
    session.refresh(db_client)
    return db_client


@router.get("/", response_model=list[ClientRead])
@requires_role(UserRole.ADMIN, UserRole.OPS, UserRole.ESTIMATOR, UserRole.VIEWER)
def list_clients(session: SessionDep, current_user: CurrentUser, skip: int = 0, limit: int = 100) -> list[Client]:
    """
    List all clients.
    
    Args:
        session: Database session
        skip: Number of records to skip
        limit: Maximum number of records to return
        
    Returns:
        list[Client]: List of clients
    """
    clients = session.exec(select(Client).offset(skip).limit(limit)).all()
    return list(clients)


@router.get("/{client_id}", response_model=ClientRead)
@requires_role(UserRole.ADMIN, UserRole.OPS, UserRole.ESTIMATOR, UserRole.VIEWER)
def get_client(client_id: int, session: SessionDep, current_user: CurrentUser) -> Client:
    """
    Get a client by ID.
    
    Args:
        client_id: Client ID
        session: Database session
        
    Returns:
        Client: Client object
    """
    client = session.get(Client, client_id)
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Client not found"
        )
    return client


@router.put("/{client_id}", response_model=ClientRead)
@requires_role(UserRole.ADMIN, UserRole.OPS, UserRole.ESTIMATOR)
def update_client(client_id: int, client_update: ClientUpdate, session: SessionDep, current_user: CurrentUser) -> Client:
    """
    Update a client.
    
    Args:
        client_id: Client ID
        client_update: Updated client data
        session: Database session
        
    Returns:
        Client: Updated client
    """
    db_client = session.get(Client, client_id)
    if not db_client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Client not found"
        )
    
    # Update fields
    update_data = client_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_client, field, value)
    
    from datetime import datetime
    db_client.updated_at = datetime.utcnow()
    
    session.add(db_client)
    session.commit()
    session.refresh(db_client)
    return db_client


@router.delete("/{client_id}", status_code=status.HTTP_204_NO_CONTENT)
@requires_role(UserRole.ADMIN)
def delete_client(client_id: int, session: SessionDep, current_user: CurrentUser) -> None:
    """
    Delete a client.
    
    Args:
        client_id: Client ID
        session: Database session
    """
    client = session.get(Client, client_id)
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Client not found"
        )
    
    session.delete(client)
    session.commit()
