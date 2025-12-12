"""Document and template services."""
import os
from pathlib import Path
from typing import Any

from jinja2 import Template
from weasyprint import HTML

# Storage directory for generated documents
STORAGE_DIR = Path("storage/documents")
STORAGE_DIR.mkdir(parents=True, exist_ok=True)


def render_template(template_body: str, context: dict[str, Any]) -> str:
    """
    Render a Jinja2 template with the given context.
    
    Args:
        template_body: Jinja2 template string
        context: Dictionary of template variables
        
    Returns:
        str: Rendered HTML
    """
    template = Template(template_body)
    return template.render(**context)


def generate_pdf(html: str) -> bytes:
    """
    Generate a PDF from HTML string.
    
    Args:
        html: HTML content
        
    Returns:
        bytes: PDF file content
    """
    pdf_bytes = HTML(string=html).write_pdf()
    return pdf_bytes


def save_pdf(document_bytes: bytes, storage_path: str) -> None:
    """
    Save PDF bytes to file system.
    
    Args:
        document_bytes: PDF file content
        storage_path: Relative path under storage directory
    """
    full_path = STORAGE_DIR / storage_path
    full_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(full_path, "wb") as f:
        f.write(document_bytes)


def generate_unique_path(entity_type: str, entity_id: int, filename: str) -> str:
    """
    Generate a unique storage path for a document.
    
    Args:
        entity_type: Type of entity (quote, job, client, etc.)
        entity_id: Entity ID
        filename: Original filename
        
    Returns:
        str: Relative storage path
    """
    from datetime import datetime
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    safe_filename = "".join(c for c in filename if c.isalnum() or c in "._- ")
    return f"{entity_type}/{entity_id}/{timestamp}_{safe_filename}"


def get_document_path(storage_path: str) -> Path:
    """
    Get full filesystem path for a document.
    
    Args:
        storage_path: Relative storage path
        
    Returns:
        Path: Full filesystem path
    """
    return STORAGE_DIR / storage_path
