"""Leads API routes"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.db.database import get_db
from app.models.user import User
from app.models.lead import Lead, LeadStatus
from app.schemas.lead import LeadCreate, LeadUpdate, LeadResponse, LeadEnrichRequest, LeadEnrichResponse
from app.api.dependencies import get_current_active_user
from app.agents.lead_enrichment_agent import LeadEnrichmentAgent

router = APIRouter()


@router.get("/", response_model=List[LeadResponse])
async def list_leads(
    skip: int = 0,
    limit: int = 100,
    status: LeadStatus = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List all leads for current user"""
    
    query = db.query(Lead).filter(Lead.user_id == current_user.id)
    
    if status:
        query = query.filter(Lead.status == status)
    
    leads = query.offset(skip).limit(limit).all()
    return leads


@router.get("/{lead_id}", response_model=LeadResponse)
async def get_lead(
    lead_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get lead by ID"""
    
    lead = db.query(Lead).filter(
        Lead.id == lead_id,
        Lead.user_id == current_user.id
    ).first()
    
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found"
        )
    
    return lead


@router.post("/", response_model=LeadResponse, status_code=status.HTTP_201_CREATED)
async def create_lead(
    lead_data: LeadCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new lead"""
    
    # Check if lead already exists
    existing_lead = db.query(Lead).filter(
        Lead.email == lead_data.email,
        Lead.user_id == current_user.id
    ).first()
    
    if existing_lead:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Lead with this email already exists"
        )
    
    # Create new lead
    new_lead = Lead(
        user_id=current_user.id,
        **lead_data.model_dump()
    )
    
    db.add(new_lead)
    db.commit()
    db.refresh(new_lead)
    
    return new_lead


@router.put("/{lead_id}", response_model=LeadResponse)
async def update_lead(
    lead_id: int,
    lead_update: LeadUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update lead"""
    
    lead = db.query(Lead).filter(
        Lead.id == lead_id,
        Lead.user_id == current_user.id
    ).first()
    
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found"
        )
    
    # Update fields
    update_data = lead_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(lead, field, value)
    
    db.commit()
    db.refresh(lead)
    
    return lead


@router.delete("/{lead_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_lead(
    lead_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Delete lead"""
    
    lead = db.query(Lead).filter(
        Lead.id == lead_id,
        Lead.user_id == current_user.id
    ).first()
    
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found"
        )
    
    db.delete(lead)
    db.commit()
    
    return None


@router.post("/enrich", response_model=LeadEnrichResponse)
async def enrich_lead(
    request: LeadEnrichRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Enrich lead data using external APIs"""
    
    lead = db.query(Lead).filter(
        Lead.id == request.lead_id,
        Lead.user_id == current_user.id
    ).first()
    
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found"
        )
    
    # Use lead enrichment agent
    agent = LeadEnrichmentAgent()
    
    try:
        result = await agent.run({
            "email": lead.email,
            "company": lead.company,
            "name": f"{lead.first_name} {lead.last_name}" if lead.first_name else None
        })
        
        if result.get("success"):
            enriched_data = result.get("data", {})
            
            # Update lead with enriched data
            if enriched_data.get("first_name"):
                lead.first_name = enriched_data["first_name"]
            if enriched_data.get("last_name"):
                lead.last_name = enriched_data["last_name"]
            if enriched_data.get("job_title"):
                lead.job_title = enriched_data["job_title"]
            if enriched_data.get("company"):
                lead.company = enriched_data["company"]
            if enriched_data.get("company_website"):
                lead.company_website = enriched_data["company_website"]
            if enriched_data.get("company_size"):
                lead.company_size = str(enriched_data["company_size"])
            if enriched_data.get("industry"):
                lead.industry = enriched_data["industry"]
            if enriched_data.get("location"):
                lead.location = str(enriched_data["location"])
            if enriched_data.get("linkedin_url"):
                lead.linkedin_url = enriched_data["linkedin_url"]
            
            lead.enrichment_data = str(enriched_data)
            
            db.commit()
            db.refresh(lead)
            
            return LeadEnrichResponse(
                lead_id=lead.id,
                enriched=True,
                message="Lead enriched successfully",
                data=enriched_data
            )
        else:
            return LeadEnrichResponse(
                lead_id=lead.id,
                enriched=False,
                message=result.get("error", "Enrichment failed")
            )
            
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Enrichment failed: {str(e)}"
        )
