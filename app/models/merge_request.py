from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, DateTime, ForeignKey, func
from datetime import datetime
from app.core.database import Base

class MergeRequest(Base):
    __tablename__ = "merge_requests"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id"), nullable=False)
    author_name: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="pending") # pending, processing, done, error
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())

    project: Mapped["Project"] = relationship("Project", back_populates="merge_requests")
    analysis_result: Mapped["AnalysisResult"] = relationship("AnalysisResult", back_populates="merge_request", uselist=False)
