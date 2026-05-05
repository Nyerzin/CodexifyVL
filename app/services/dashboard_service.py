from sqlalchemy import select, func, and_, desc
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import Project, MergeRequest, AnalysisResult
from app.schemas.dashboard import DashboardOverview, ProjectDashboard, AuthorDashboard, StatusCount, AnalysisSummary
from typing import List, Optional
from datetime import datetime

class DashboardService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_overview(self, start_date: Optional[datetime] = None, end_date: Optional[datetime] = None) -> DashboardOverview:
        # Filtros de data
        filters = []
        if start_date:
            filters.append(AnalysisResult.created_at >= start_date)
        if end_date:
            filters.append(AnalysisResult.created_at <= end_date)

        # 1. Totais básicos
        total_projects = await self.db.scalar(select(func.count(Project.id)))
        total_mrs = await self.db.scalar(select(func.count(MergeRequest.id)))
        
        # 2. Métricas de Analysis
        analysis_query = select(
            func.count(AnalysisResult.id).label("total_analyses"),
            func.avg(AnalysisResult.score).label("avg_score")
        ).where(*filters)
        
        analysis_stats = await self.db.execute(analysis_query)
        stats = analysis_stats.first()
        
        # 3. Distribuição de status
        status_query = select(
            AnalysisResult.status,
            func.count(AnalysisResult.id)
        ).where(*filters).group_by(AnalysisResult.status)
        
        status_results = await self.db.execute(status_query)
        status_map = {row[0]: row[1] for row in status_results.all()}
        
        # 4. Últimas 10 análises
        recent_query = select(
            AnalysisResult.id,
            Project.name.label("project_name"),
            MergeRequest.author_name,
            AnalysisResult.score,
            AnalysisResult.status,
            AnalysisResult.created_at
        ).join(MergeRequest, AnalysisResult.merge_request_id == MergeRequest.id)\
         .join(Project, MergeRequest.project_id == Project.id)\
         .where(*filters)\
         .order_by(desc(AnalysisResult.created_at))\
         .limit(10)
        
        recent_results = await self.db.execute(recent_query)
        recent_analyses = [AnalysisSummary(**row._asdict()) for row in recent_results.all()]

        return DashboardOverview(
            total_projects=total_projects or 0,
            total_merge_requests=total_mrs or 0,
            total_analyses=stats.total_analyses or 0,
            average_score=round(float(stats.avg_score or 0), 2),
            status_distribution=StatusCount(
                error=status_map.get("error", 0),
                warning=status_map.get("warning", 0),
                success=status_map.get("success", 0)
            ),
            recent_analyses=recent_analyses
        )

    async def get_project_dashboard(self, project_id: int, page: int = 1, limit: int = 10) -> ProjectDashboard:
        project = await self.db.get(Project, project_id)
        if not project:
            return None

        # Métricas do projeto
        stats_query = select(
            func.avg(AnalysisResult.score).label("avg_score"),
            func.count(MergeRequest.id).label("total_mrs")
        ).join(MergeRequest, AnalysisResult.merge_request_id == MergeRequest.id)\
         .where(MergeRequest.project_id == project_id)
        
        stats = (await self.db.execute(stats_query)).first()

        # Distribuição de status
        status_query = select(
            AnalysisResult.status,
            func.count(AnalysisResult.id)
        ).join(MergeRequest, AnalysisResult.merge_request_id == MergeRequest.id)\
         .where(MergeRequest.project_id == project_id)\
         .group_by(AnalysisResult.status)
        
        status_results = await self.db.execute(status_query)
        status_map = {row[0]: row[1] for row in status_results.all()}

        # Histórico (Paginação)
        history_query = select(
            AnalysisResult.id,
            func.cast(project.name, AnalysisResult.status).label("project_name"), # dummy for schema compatibility
            MergeRequest.author_name,
            AnalysisResult.score,
            AnalysisResult.status,
            AnalysisResult.created_at
        ).join(MergeRequest, AnalysisResult.merge_request_id == MergeRequest.id)\
         .where(MergeRequest.project_id == project_id)\
         .order_by(desc(AnalysisResult.created_at))\
         .offset((page - 1) * limit)\
         .limit(limit)
        
        history_results = await self.db.execute(history_query)
        history = [
            AnalysisSummary(
                id=row.id,
                project_name=project.name,
                author_name=row.author_name,
                score=row.score,
                status=row.status,
                created_at=row.created_at
            ) for row in history_results.all()
        ]

        return ProjectDashboard(
            project_id=project_id,
            project_name=project.name,
            average_score=round(float(stats.avg_score or 0), 2),
            total_mrs=stats.total_mrs or 0,
            status_distribution=StatusCount(
                error=status_map.get("error", 0),
                warning=status_map.get("warning", 0),
                success=status_map.get("success", 0)
            ),
            analysis_history=history
        )

    async def get_author_dashboard(self, author_name: str) -> AuthorDashboard:
        # Métricas do autor
        stats_query = select(
            func.avg(AnalysisResult.score).label("avg_score"),
            func.count(AnalysisResult.id).label("total_analyses")
        ).join(MergeRequest, AnalysisResult.merge_request_id == MergeRequest.id)\
         .where(MergeRequest.author_name == author_name)
        
        stats = (await self.db.execute(stats_query)).first()

        # Histórico
        history_query = select(
            AnalysisResult.id,
            Project.name.label("project_name"),
            func.cast(author_name, AnalysisResult.status).label("author_name"),
            AnalysisResult.score,
            AnalysisResult.status,
            AnalysisResult.created_at
        ).join(MergeRequest, AnalysisResult.merge_request_id == MergeRequest.id)\
         .join(Project, MergeRequest.project_id == Project.id)\
         .where(MergeRequest.author_name == author_name)\
         .order_by(desc(AnalysisResult.created_at))\
         .limit(20)
        
        history_results = await self.db.execute(history_query)
        history = [
            AnalysisSummary(
                id=row.id,
                project_name=row.project_name,
                author_name=author_name,
                score=row.score,
                status=row.status,
                created_at=row.created_at
            ) for row in history_results.all()
        ]

        return AuthorDashboard(
            author_name=author_name,
            average_score=round(float(stats.avg_score or 0), 2),
            total_analyses=stats.total_analyses or 0,
            analysis_history=history
        )
