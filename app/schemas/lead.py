"""Lead schemas for API requests and responses"""

from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime
from app.models.lead import LeadStatus


class LeadBase(BaseModel):
    """Base lead schema"""
    email: EmailStr
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    company: Optional[str] = None
    job_title: Optional[str] = None
    phone: Optional[str] = None
    source: Optional[str] = None


class LeadCreate(LeadBase):
    """Schema for creating a new lead"""
    pass


class LeadUpdate(BaseModel):
    """Schema for updating a lead"""
    email: Optional[EmailStr] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    company: Optional[str] = None
    job_title: Optional[str] = None
    phone: Optional[str] = None
    linkedin_url: Optional[str] = None
    company_website: Optional[str] = None
    status: Optional[LeadStatus] = None
    notes: Optional[str] = None


class LeadResponse(LeadBase):
    """Schema for lead response"""
    id: int
    user_id: int
    linkedin_url: Optional[str] = None
    company_website: Optional[str] = None
    company_size: Optional[str] = None
    industry: Optional[str] = None
    location: Optional[str] = None
    score: float
    status: LeadStatus
    notes: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class LeadEnrichRequest(BaseModel):
    """Schema for lead enrichment request"""
    lead_id: int


class LeadEnrichResponse(BaseModel):
    """Schema for lead enrichment response"""
    lead_id: int
    enriched: bool
    message: str
    data: Optional[dict] = None
