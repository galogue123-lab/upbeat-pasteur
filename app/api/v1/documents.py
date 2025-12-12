"""Document API routes."""
from fastapi import APIRouter, HTTPException, status
from fastapi.responses import FileResponse
from sqlmodel import select

from app.api.deps import SessionDep, CurrentUser
from app.core.rbac import UserRole, requires_role
from app.models.document import Document
from app.models.quote import Quote
from app.models.template import Template
from app.services.document_service import (
    render_template,
    generate_pdf,
    save_pdf,
    generate_unique_path,
    get_document_path
)

router = APIRouter()


@router.post("/quotes/{quote_id}/generate_pdf", status_code=status.HTTP_201_CREATED)
@requires_role(UserRole.ADMIN, UserRole.ESTIMATOR)
def generate_quote_pdf(quote_id: int, session: SessionDep, current_user: CurrentUser) -> dict:
    """
    Generate a PDF for a quote.
    
    Args:
        quote_id: Quote ID
        session: Database session
        current_user: Current authenticated user
        
    Returns:
        dict: Document information
    """
    # Get quote
    quote = session.get(Quote, quote_id)
    if not quote:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Quote not found"
        )
    
    # Get active template for quotes
    template = session.exec(
        select(Template)
        .where(Template.type == "quote")
        .where(Template.active == True)
    ).first()
    
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No active quote template found"
        )
    
    # Prepare context
    context = {
        "quote": quote,
        "quote_number": quote.quote_number,
        "subtotal": quote.subtotal,
        "tax": quote.tax,
        "total": quote.total,
        "valid_until": quote.valid_until,
        "client_message": quote.client_message or "",
    }
    
    # Render template
    html = render_template(template.body, context)
    
    # Generate PDF
    pdf_bytes = generate_pdf(html)
    
    # Generate storage path
    filename = f"quote_{quote.quote_number}.pdf"
    storage_path = generate_unique_path("quote", quote_id, filename)
    
    # Save PDF
    save_pdf(pdf_bytes, storage_path)
    
    # Create document record
    document = Document(
        related_entity_type="quote",
        related_entity_id=quote_id,
        type="quote_pdf",
        storage_path=storage_path,
        created_by_user_id=current_user.id
    )
    session.add(document)
    session.commit()
    session.refresh(document)
    
    return {
        "document_id": document.id,
        "storage_path": storage_path,
        "message": "PDF generated successfully"
    }


@router.get("/documents/{document_id}/download")
@requires_role(UserRole.ADMIN, UserRole.ESTIMATOR, UserRole.OPS, UserRole.FINANCE, UserRole.VIEWER)
def download_document(document_id: int, session: SessionDep, current_user: CurrentUser) -> FileResponse:
    """
    Download a document file.
    
    Args:
        document_id: Document ID
        session: Database session
        current_user: Current authenticated user
        
    Returns:
        FileResponse: File download response
    """
    document = session.get(Document, document_id)
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    file_path = get_document_path(document.storage_path)
    
    if not file_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document file not found on disk"
        )
    
    filename = file_path.name
    return FileResponse(
        path=str(file_path),
        filename=filename,
        media_type="application/pdf"
    )
