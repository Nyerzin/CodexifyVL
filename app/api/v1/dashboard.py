from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.services.dashboard_service import DashboardService
from app.schemas.dashboard import DashboardOverview, ProjectDashboard, AuthorDashboard
from datetime import datetime
from typing import Optional

router = APIRouter(prefix="/dashboard", tags=["dashboard"])

@router.get("/overview", response_model=DashboardOverview)
async def get_overview(
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    service = DashboardService(db)
    return await service.get_overview(start_date, end_date)

@router.get("/project/{project_id}", response_model=ProjectDashboard)
async def get_project_dashboard(
    project_id: int,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    service = DashboardService(db)
    dashboard = await service.get_project_dashboard(project_id, page, limit)
    if not dashboard:
        raise HTTPException(status_code=404, detail="Project not found")
    return dashboard

@router.get("/author/{author_name}", response_model=AuthorDashboard)
async def get_author_dashboard(
    author_name: str,
    db: AsyncSession = Depends(get_db)
):
    service = DashboardService(db)
    return await service.get_author_dashboard(author_name)
