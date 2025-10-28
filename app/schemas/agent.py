"""Agent schemas for API requests and responses"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime


class AgentTaskRequest(BaseModel):
    """Schema for agent task request"""
    agent_type: str = Field(..., description="Type of agent to execute")
    input_data: Dict[str, Any] = Field(..., description="Input data for the agent")
    priority: Optional[str] = "medium"
    scheduled_for: Optional[datetime] = None


class AgentTaskResponse(BaseModel):
    """Schema for agent task response"""
    task_id: int
    agent_type: str
    status: str
    message: str
    celery_task_id: Optional[str] = None


class AgentStatusResponse(BaseModel):
    """Schema for agent status response"""
    agent_type: str
    available: bool
    description: str
    capabilities: List[str]


class AgentListResponse(BaseModel):
    """Schema for listing all available agents"""
    agents: List[AgentStatusResponse]
    total: int


class TaskStatusRequest(BaseModel):
    """Schema for checking task status"""
    task_id: int


class TaskStatusResponse(BaseModel):
    """Schema for task status response"""
    task_id: int
    agent_type: str
    status: str
    input_data: Optional[Dict[str, Any]] = None
    output_data: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True
