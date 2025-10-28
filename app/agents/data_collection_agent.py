"""Data Collection Agent - Collects data from various endpoints"""

from typing import Dict, Any, List
import httpx
from bs4 import BeautifulSoup
from app.agents.base_agent import BaseAgent


class DataCollectionAgent(BaseAgent):
    """Agent for collecting data from web sources and APIs"""
    
    def __init__(self):
        super().__init__(
            agent_type="data_collection",
            description="Collects and aggregates data from websites, APIs, and other sources"
        )
        self.capabilities = [
            "Web scraping",
            "API data fetching",
            "RSS feed parsing",
            "CSV/JSON data import",
            "Multi-source aggregation"
        ]
    
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Collect data from specified sources
        
        Args:
            input_data: Must contain 'sources' list with source configurations
            
        Returns:
            Collected data from all sources
        """
        sources = input_data.get("sources", [])
        if not sources:
            raise ValueError("At least one source must be specified")
        
        collected_data = {
            "total_sources": len(sources),
            "successful": 0,
            "failed": 0,
            "data": []
        }
        
        for source in sources:
            source_type = source.get("type")
            
            try:
                if source_type == "web":
                    data = await self._collect_from_web(source)
                elif source_type == "api":
                    data = await self._collect_from_api(source)
                elif source_type == "rss":
                    data = await self._collect_from_rss(source)
                else:
                    self.logger.warning(f"Unknown source type: {source_type}")
                    continue
                
                collected_data["data"].append({
                    "source": source.get("name", "Unknown"),
                    "type": source_type,
                    "data": data,
                    "success": True
                })
                collected_data["successful"] += 1
                
            except Exception as e:
                self.logger.error(f"Failed to collect from {source.get('name')}: {e}")
                collected_data["data"].append({
                    "source": source.get("name", "Unknown"),
                    "type": source_type,
                    "error": str(e),
                    "success": False
                })
                collected_data["failed"] += 1
        
        # Store collected data in vector database
        for idx, item in enumerate(collected_data["data"]):
            if item.get("success"):
                await self.store_memory(
                    collection="collected_data",
                    content=str(item.get("data")),
                    metadata={"source": item.get("source"), "type": item.get("type")},
                    doc_id=f"collection_{idx}"
                )
        
        return collected_data
    
    async def _collect_from_web(self, source: Dict[str, Any]) -> Dict[str, Any]:
        """Scrape data from a website"""
        url = source.get("url")
        selectors = source.get("selectors", {})
        
        if not url:
            raise ValueError("URL is required for web scraping")
        
        async with httpx.AsyncClient() as client:
            response = await client.get(url, timeout=30.0)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            extracted_data = {}
            for key, selector in selectors.items():
                elements = soup.select(selector)
                extracted_data[key] = [elem.get_text(strip=True) for elem in elements]
            
            return {
                "url": url,
                "extracted": extracted_data,
                "total_elements": sum(len(v) for v in extracted_data.values())
            }
    
    async def _collect_from_api(self, source: Dict[str, Any]) -> Dict[str, Any]:
        """Collect data from an API endpoint"""
        url = source.get("url")
        method = source.get("method", "GET").upper()
        headers = source.get("headers", {})
        params = source.get("params", {})
        body = source.get("body", {})
        
        if not url:
            raise ValueError("URL is required for API collection")
        
        async with httpx.AsyncClient() as client:
            if method == "GET":
                response = await client.get(url, headers=headers, params=params, timeout=30.0)
            elif method == "POST":
                response = await client.post(url, headers=headers, json=body, timeout=30.0)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
            
            response.raise_for_status()
            
            return {
                "url": url,
                "method": method,
                "status_code": response.status_code,
                "data": response.json() if response.headers.get("content-type", "").startswith("application/json") else response.text
            }
    
    async def _collect_from_rss(self, source: Dict[str, Any]) -> Dict[str, Any]:
        """Collect data from RSS feed"""
        url = source.get("url")
        
        if not url:
            raise ValueError("URL is required for RSS collection")
        
        async with httpx.AsyncClient() as client:
            response = await client.get(url, timeout=30.0)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'xml')
            items = soup.find_all('item')
            
            feed_data = []
            for item in items[:50]:  # Limit to 50 items
                feed_data.append({
                    "title": item.find('title').get_text() if item.find('title') else None,
                    "link": item.find('link').get_text() if item.find('link') else None,
                    "description": item.find('description').get_text() if item.find('description') else None,
                    "pubDate": item.find('pubDate').get_text() if item.find('pubDate') else None
                })
            
            return {
                "url": url,
                "items": feed_data,
                "total_items": len(feed_data)
            }
