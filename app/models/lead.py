"""Lead database model"""

from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from app.db.database import Base


class LeadStatus(str, enum.Enum):
    """Lead status enumeration"""
    NEW = "new"
    CONTACTED = "contacted"
    QUALIFIED = "qualified"
    UNQUALIFIED = "unqualified"
    CONVERTED = "converted"
    LOST = "lost"


class Lead(Base):
    """Lead model for managing sales leads"""
    
    __tablename__ = "leads"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Basic Information
    email = Column(String(255), index=True, nullable=False)
    first_name = Column(String(100))
    last_name = Column(String(100))
    company = Column(String(255))
    job_title = Column(String(255))
    phone = Column(String(50))
    
    # Enriched Data
    linkedin_url = Column(String(500))
    company_website = Column(String(500))
    company_size = Column(String(50))
    industry = Column(String(100))
    location = Column(String(255))
    
    # Lead Scoring
    score = Column(Float, default=0.0)
    status = Column(Enum(LeadStatus), default=LeadStatus.NEW)
    
    # Additional Data
    source = Column(String(100))  # Where the lead came from
    notes = Column(Text)
    enrichment_data = Column(Text)  # JSON data from enrichment
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_contacted_at = Column(DateTime(timezone=True))
    
    def __repr__(self):
        return f"<Lead {self.email}>"
