"""Lead Enrichment Agent - Enriches lead data from various sources"""

from typing import Dict, Any
import httpx
from app.agents.base_agent import BaseAgent
from app.core.config import settings


class LeadEnrichmentAgent(BaseAgent):
    """Agent for enriching lead information using external APIs"""
    
    def __init__(self):
        super().__init__(
            agent_type="lead_enrichment",
            description="Enriches lead data with company information, social profiles, and contact details"
        )
        self.capabilities = [
            "Email validation",
            "Company information lookup",
            "Social profile discovery",
            "Contact enrichment",
            "Job title verification"
        ]
    
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Enrich lead data
        
        Args:
            input_data: Must contain 'email' and optionally 'company', 'name'
            
        Returns:
            Enriched lead data
        """
        email = input_data.get("email")
        company = input_data.get("company")
        name = input_data.get("name")
        
        if not email:
            raise ValueError("Email is required for lead enrichment")
        
        enriched_data = {
            "email": email,
            "original_data": input_data,
            "enrichment_sources": []
        }
        
        # Enrich from Clearbit (if API key available)
        if settings.CLEARBIT_API_KEY:
            clearbit_data = await self._enrich_from_clearbit(email)
            if clearbit_data:
                enriched_data.update(clearbit_data)
                enriched_data["enrichment_sources"].append("clearbit")
        
        # Enrich from Hunter.io (if API key available)
        if settings.HUNTER_API_KEY and company:
            hunter_data = await self._enrich_from_hunter(email, company)
            if hunter_data:
                enriched_data.update(hunter_data)
                enriched_data["enrichment_sources"].append("hunter")
        
        # Basic email validation
        email_validation = await self._validate_email(email)
        enriched_data["email_valid"] = email_validation
        
        # Store enrichment in vector database for future reference
        await self.store_memory(
            collection="lead_enrichments",
            content=f"Lead: {email}, Company: {company or 'Unknown'}",
            metadata=enriched_data,
            doc_id=f"lead_{email}"
        )
        
        return enriched_data
    
    async def _enrich_from_clearbit(self, email: str) -> Dict[str, Any]:
        """Enrich data from Clearbit API"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"https://person.clearbit.com/v2/combined/find?email={email}",
                    headers={"Authorization": f"Bearer {settings.CLEARBIT_API_KEY}"},
                    timeout=10.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return {
                        "first_name": data.get("person", {}).get("name", {}).get("givenName"),
                        "last_name": data.get("person", {}).get("name", {}).get("familyName"),
                        "job_title": data.get("person", {}).get("employment", {}).get("title"),
                        "company": data.get("company", {}).get("name"),
                        "company_website": data.get("company", {}).get("domain"),
                        "company_size": data.get("company", {}).get("metrics", {}).get("employees"),
                        "industry": data.get("company", {}).get("category", {}).get("industry"),
                        "location": data.get("person", {}).get("location"),
                        "linkedin_url": data.get("person", {}).get("linkedin", {}).get("handle")
                    }
        except Exception as e:
            self.logger.warning(f"Clearbit enrichment failed: {e}")
        
        return {}
    
    async def _enrich_from_hunter(self, email: str, company: str) -> Dict[str, Any]:
        """Enrich data from Hunter.io API"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"https://api.hunter.io/v2/email-verifier",
                    params={"email": email, "api_key": settings.HUNTER_API_KEY},
                    timeout=10.0
                )
                
                if response.status_code == 200:
                    data = response.json().get("data", {})
                    return {
                        "email_score": data.get("score"),
                        "email_status": data.get("status"),
                        "first_name": data.get("first_name"),
                        "last_name": data.get("last_name"),
                        "position": data.get("position")
                    }
        except Exception as e:
            self.logger.warning(f"Hunter enrichment failed: {e}")
        
        return {}
    
    async def _validate_email(self, email: str) -> bool:
        """Basic email validation"""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
