"""Dashboard API routes."""
from datetime import datetime, timedelta
from decimal import Decimal

from fastapi import APIRouter
from sqlmodel import select, func, and_, or_

from app.api.deps import SessionDep, CurrentUser
from app.core.rbac import UserRole, requires_role
from app.models.lead import Lead
from app.models.quote import Quote
from app.models.job import Job
from app.models.job_cost import JobCost
from app.models.expense import Expense

router = APIRouter()


@router.get("/pipeline")
@requires_role(UserRole.ADMIN, UserRole.ESTIMATOR, UserRole.OPS, UserRole.FINANCE, UserRole.VIEWER)
def get_pipeline(session: SessionDep, current_user: CurrentUser) -> dict:
    """
    Get pipeline metrics: leads and quotes by status.
    
    Args:
        session: Database session
        current_user: Current authenticated user
        
    Returns:
        dict: Pipeline metrics
    """
    # Count leads by status
    lead_stats = {}
    for status_value in ["new", "contacted", "quoted", "won", "lost"]:
        count = session.exec(
            select(func.count(Lead.id)).where(Lead.status == status_value)
        ).first() or 0
        lead_stats[status_value] = count
    
    # Count quotes by status
    quote_stats = {}
    for status_value in ["draft", "internal_review", "ready_to_send", "sent", "accepted", "rejected", "expired"]:
        count = session.exec(
            select(func.count(Quote.id)).where(Quote.status == status_value)
        ).first() or 0
        quote_stats[status_value] = count
    
    return {
        "leads": lead_stats,
        "quotes": quote_stats
    }


@router.get("/jobs")
@requires_role(UserRole.ADMIN, UserRole.OPS, UserRole.FINANCE, UserRole.VIEWER)
def get_jobs_dashboard(session: SessionDep, current_user: CurrentUser) -> dict:
    """
    Get job metrics: jobs by status.
    
    Args:
        session: Database session
        current_user: Current authenticated user
        
    Returns:
        dict: Job metrics
    """
    job_stats = {}
    for status_value in ["scheduled", "in_progress", "on_hold", "completed", "cancelled"]:
        count = session.exec(
            select(func.count(Job.id)).where(Job.status == status_value)
        ).first() or 0
        job_stats[status_value] = count
    
    return {"jobs_by_status": job_stats}


@router.get("/finance/summary")
@requires_role(UserRole.ADMIN, UserRole.FINANCE, UserRole.OPS)
def get_finance_summary(session: SessionDep, current_user: CurrentUser) -> dict:
    """
    Get financial summary.
    
    Args:
        session: Database session
        current_user: Current authenticated user
        
    Returns:
        dict: Financial metrics
    """
    # Sum of job costs
    total_job_costs = session.exec(
        select(func.sum(JobCost.amount))
    ).first() or Decimal("0.00")
    
    # Expected revenue from accepted quotes
    expected_revenue = session.exec(
        select(func.sum(Quote.total)).where(Quote.status == "accepted")
    ).first() or Decimal("0.00")
    
    # Total expenses this month
    first_of_month = datetime.utcnow().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    expenses_this_month = session.exec(
        select(func.sum(Expense.amount)).where(Expense.date >= first_of_month.date())
    ).first() or Decimal("0.00")
    
    # Total accepted quotes this month
    accepted_quotes_this_month = session.exec(
        select(func.sum(Quote.total)).where(
            and_(
                Quote.status == "accepted",
                Quote.updated_at >= first_of_month
            )
        )
    ).first() or Decimal("0.00")
    
    return {
        "total_job_costs": float(total_job_costs),
        "expected_revenue": float(expected_revenue),
        "expenses_this_month": float(expenses_this_month),
        "accepted_quotes_this_month": float(accepted_quotes_this_month),
        "projected_profit": float(expected_revenue - total_job_costs)
    }


@router.get("/alerts")
@requires_role(UserRole.ADMIN, UserRole.ESTIMATOR, UserRole.OPS, UserRole.FINANCE)
def get_alerts(session: SessionDep, current_user: CurrentUser) -> dict:
    """
    Get system alerts and warnings.
    
    Args:
        session: Database session
        current_user: Current authenticated user
        
    Returns:
        dict: Alert data
    """
    alerts = []
    
    # Quotes expiring soon (within 7 days)
    expiring_soon = datetime.utcnow().date() + timedelta(days=7)
    expiring_quotes = session.exec(
        select(Quote).where(
            and_(
                Quote.valid_until <= expiring_soon,
                Quote.valid_until >= datetime.utcnow().date(),
                Quote.status.in_(["sent", "ready_to_send"])
            )
        )
    ).all()
    
    for quote in expiring_quotes:
        alerts.append({
            "type": "quote_expiring",
            "severity": "warning",
            "message": f"Quote {quote.quote_number} expires on {quote.valid_until}",
            "entity_type": "quote",
            "entity_id": quote.id
        })
    
    # Jobs missing start/end dates
    jobs_missing_dates = session.exec(
        select(Job).where(
            and_(
                Job.status.in_(["scheduled", "in_progress"]),
                or_(
                    Job.scheduled_start == None,
                    Job.scheduled_end == None
                )
            )
        )
    ).all()
    
    for job in jobs_missing_dates:
        alerts.append({
            "type": "job_missing_dates",
            "severity": "warning",
            "message": f"Job {job.job_number} is missing scheduled dates",
            "entity_type": "job",
            "entity_id": job.id
        })
    
    # Leads with no follow-up (created > 7 days ago, status still "new")
    stale_date = datetime.utcnow() - timedelta(days=7)
    stale_leads = session.exec(
        select(Lead).where(
            and_(
                Lead.status == "new",
                Lead.created_at < stale_date
            )
        )
    ).all()
    
    for lead in stale_leads:
        alerts.append({
            "type": "stale_lead",
            "severity": "info",
            "message": f"Lead #{lead.id} has no follow-up for over 7 days",
            "entity_type": "lead",
            "entity_id": lead.id
        })
    
    return {"alerts": alerts, "count": len(alerts)}
