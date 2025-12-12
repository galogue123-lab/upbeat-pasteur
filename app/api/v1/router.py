"""Main API v1 router."""

from fastapi import APIRouter

from app.api.v1 import (
    auth,
    clients,
    intake,
    job_costs,
    jobs,
    leads,
    quote_items,
    quotes,
    templates,
    users,
)

router = APIRouter()

router.include_router(auth.router, prefix="/auth", tags=["auth"])
router.include_router(users.router, prefix="/users", tags=["users"])
router.include_router(clients.router, prefix="/clients", tags=["clients"])
router.include_router(leads.router, prefix="/leads", tags=["leads"])
router.include_router(quotes.router, prefix="/quotes", tags=["quotes"])
router.include_router(quote_items.router, prefix="/quotes", tags=["quote-items"])
router.include_router(jobs.router, prefix="/jobs", tags=["jobs"])
router.include_router(job_costs.router, prefix="/jobs", tags=["job-costs"])
router.include_router(templates.router, prefix="/templates", tags=["templates"])
# router.include_router(documents.router, prefix="", tags=["documents"])  # Disabled: WeasyPrint dependency issue
# router.include_router(dashboard.router, prefix="/dashboard", tags=["dashboard"])  # Disabled: Expense model Pydantic error
router.include_router(intake.router, prefix="", tags=["intake"])
