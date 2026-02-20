from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from database import Base


class Competitor(Base):
    __tablename__ = "competitors"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False)
    website = Column(String)
    description = Column(Text)
    industry = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    collected_data = relationship("CollectedData", back_populates="competitor", cascade="all, delete-orphan")


class CollectedData(Base):
    __tablename__ = "collected_data"

    id = Column(Integer, primary_key=True, autoincrement=True)
    competitor_id = Column(Integer, ForeignKey("competitors.id"), nullable=False)
    category = Column(String, nullable=False)  # features | pricing | company_info
    content = Column(Text, nullable=False)  # JSON string
    source_url = Column(String)
    collected_at = Column(DateTime, default=datetime.utcnow)

    competitor = relationship("Competitor", back_populates="collected_data")


class AnalysisReport(Base):
    __tablename__ = "analysis_reports"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String, nullable=False)
    competitor_ids = Column(Text, nullable=False)  # JSON array
    content = Column(Text, nullable=False)  # Markdown
    created_at = Column(DateTime, default=datetime.utcnow)
