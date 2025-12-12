"""Quote intake API route for field submissions."""
from datetime import datetime
from decimal import Decimal

from fastapi import APIRouter, HTTPException, status
from sqlmodel import select

from app.api.deps import SessionDep, CurrentUser
from app.core.rbac import UserRole, requires_role
from app.models.client import Client
from app.models.site import Site
from app.models.lead import Lead
from app.models.quote import Quote, QuoteLineItem
from app.schemas.quote_intake import QuoteIntakeRequest, QuoteIntakeResponse

router = APIRouter()


def generate_quote_number(session: SessionDep) -> str:
    """Generate next quote number."""
    year = datetime.utcnow().year
    # Get last quote number for this year
    last_quote = session.exec(
        select(Quote)
        .where(Quote.quote_number.like(f"EB-{year}-%"))
        .order_by(Quote.id.desc())
    ).first()
    
    if last_quote:
        # Extract sequence number and increment
        parts = last_quote.quote_number.split("-")
        seq = int(parts[2]) + 1
    else:
        seq = 1
    
    return f"EB-{year}-{seq:04d}"


@router.post("/quotes/intake", response_model=QuoteIntakeResponse, status_code=status.HTTP_201_CREATED)
@requires_role(UserRole.ADMIN, UserRole.ESTIMATOR, UserRole.OPS)
def quote_intake(intake: QuoteIntakeRequest, session: SessionDep, current_user: CurrentUser) -> QuoteIntakeResponse:
    """
    Process a quote intake submission from the field.
    
    This endpoint:
    - Creates or reuses a client (matched by phone/email)
    - Creates a new site
    - Creates a lead
    - Creates a quote with line items
    - Sets quote status to "internal_review"
    
    Args:
        intake: Quote intake data
        session: Database session
        current_user: Current authenticated user
        
    Returns:
        QuoteIntakeResponse: Created quote information
    """
    # Try to find existing client by phone or email
    existing_client = None
    if intake.client_email:
        existing_client = session.exec(
            select(Client).where(Client.email == intake.client_email)
        ).first()
    
    if not existing_client and intake.client_phone:
        existing_client = session.exec(
            select(Client).where(Client.phone == intake.client_phone)
        ).first()
    
    # Create or reuse client
    if existing_client:
        client = existing_client
    else:
        client = Client(
            name=intake.client_name,
            phone=intake.client_phone,
            email=intake.client_email
        )
        session.add(client)
        session.commit()
        session.refresh(client)
    
    # Create site
    site = Site(
        client_id=client.id,
        address=intake.site_address,
        city=intake.site_city,
        postal_code=intake.site_postal_code,
        access_notes=intake.site_access_notes
    )
    session.add(site)
    session.commit()
    session.refresh(site)
    
    # Create lead
    lead = Lead(
        client_id=client.id,
        site_id=site.id,
        source="field_intake",
        status="contacted"
    )
    session.add(lead)
    session.commit()
    session.refresh(lead)
    
    # Calculate totals
    subtotal = sum(
        Decimal(str(item.quantity)) * item.unit_price
        for item in intake.line_items
    )
    tax = subtotal * Decimal("0.13")  # 13% HST (adjust as needed)
    total = subtotal + tax
    
    # Create quote
    quote_number = generate_quote_number(session)
    quote = Quote(
        lead_id=lead.id,
        client_id=client.id,
        site_id=site.id,
        quote_number=quote_number,
        status="internal_review",
        subtotal=subtotal,
        tax=tax,
        total=total,
        internal_notes=intake.scope_summary,
        created_by_user_id=current_user.id
    )
    session.add(quote)
    session.commit()
    session.refresh(quote)
    
    # Create line items
    for item in intake.line_items:
        line_total = Decimal(str(item.quantity)) * item.unit_price
        line_item = QuoteLineItem(
            quote_id=quote.id,
            description=item.description,
            quantity=item.quantity,
            unit=item.unit,
            unit_price=item.unit_price,
            line_total=line_total,
            category=item.category
        )
        session.add(line_item)
    
    session.commit()
    
    return QuoteIntakeResponse(
        quote_id=quote.id,
        quote_number=quote.quote_number,
        client_id=client.id,
        site_id=site.id,
        message="Quote intake processed successfully"
    )
