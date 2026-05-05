from pydantic import BaseModel
from datetime import datetime
from typing import List, Dict, Any, Optional

class StatusCount(BaseModel):
    error: int = 0
    warning: int = 0
    success: int = 0

class AnalysisSummary(BaseModel):
    id: int
    project_name: str
    author_name: str
    score: int
    status: str
    created_at: datetime

class DashboardOverview(BaseModel):
    total_projects: int
    total_merge_requests: int
    total_analyses: int
    average_score: float
    status_distribution: StatusCount
    recent_analyses: List[AnalysisSummary]

class ProjectDashboard(BaseModel):
    project_id: int
    project_name: str
    average_score: float
    total_mrs: int
    status_distribution: StatusCount
    analysis_history: List[AnalysisSummary]

class AuthorDashboard(BaseModel):
    author_name: str
    average_score: float
    total_analyses: int
    analysis_history: List[AnalysisSummary]
