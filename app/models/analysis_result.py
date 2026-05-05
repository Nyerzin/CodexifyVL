from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, String, DateTime, ForeignKey, func
from datetime import datetime
from app.core.database import Base

class AnalysisResult(Base):
    __tablename__ = "analysis_results"

    id: Mapped[int] = mapped_column(primary_key=True)
    merge_request_id: Mapped[int] = mapped_column(ForeignKey("merge_requests.id"), unique=True, nullable=False)
    score: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(String(50), nullable=False) # success, warning, error
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())

    merge_request: Mapped["MergeRequest"] = relationship("MergeRequest", back_populates="analysis_result")
