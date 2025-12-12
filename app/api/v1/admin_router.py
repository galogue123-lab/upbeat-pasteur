from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

templates = Jinja2Templates(directory="app/templates")

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    data = {
        "active_jobs": 0,
        "pending_tasks": 0,
        "outstanding_invoices": 0,
        "monthly_expenses": 0,
    }
    return templates.TemplateResponse(
        "admin/dashboard.html", {"request": request, "data": data}
    )
