"""Agents API routes"""

from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import Dict, Any
from datetime import datetime
from app.db.database import get_db
from app.models.user import User
from app.models.task import Task, TaskStatus, TaskPriority
from app.schemas.agent import (
    AgentTaskRequest,
    AgentTaskResponse,
    AgentStatusResponse,
    AgentListResponse,
    TaskStatusResponse
)
from app.api.dependencies import get_current_active_user
from app.agents.lead_enrichment_agent import LeadEnrichmentAgent
from app.agents.data_collection_agent import DataCollectionAgent
from app.agents.data_cleaning_agent import DataCleaningAgent
from app.agents.email_marketing_agent import EmailMarketingAgent
from app.agents.content_generation_agent import ContentGenerationAgent

router = APIRouter()

# Initialize agents
AGENTS = {
    "lead_enrichment": LeadEnrichmentAgent(),
    "data_collection": DataCollectionAgent(),
    "data_cleaning": DataCleaningAgent(),
    "email_marketing": EmailMarketingAgent(),
    "content_generation": ContentGenerationAgent()
}


async def execute_agent_task(task_id: int, agent_type: str, input_data: Dict[str, Any], db: Session):
    """Execute agent task in background"""
    
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        return
    
    try:
        # Update task status
        task.status = TaskStatus.RUNNING
        task.started_at = datetime.utcnow()
        db.commit()
        
        # Get agent
        agent = AGENTS.get(agent_type)
        if not agent:
            raise ValueError(f"Unknown agent type: {agent_type}")
        
        # Execute agent
        result = await agent.run(input_data)
        
        # Update task with results
        task.status = TaskStatus.COMPLETED if result.get("success") else TaskStatus.FAILED
        task.output_data = result
        task.completed_at = datetime.utcnow()
        
        if not result.get("success"):
            task.error_message = result.get("error", "Unknown error")
        
    except Exception as e:
        task.status = TaskStatus.FAILED
        task.error_message = str(e)
        task.completed_at = datetime.utcnow()
    
    finally:
        db.commit()


@router.get("/", response_model=AgentListResponse)
async def list_agents(current_user: User = Depends(get_current_active_user)):
    """List all available agents"""
    
    agents_info = []
    for agent_type, agent in AGENTS.items():
        info = agent.get_info()
        agents_info.append(AgentStatusResponse(**info))
    
    return {
        "agents": agents_info,
        "total": len(agents_info)
    }


@router.get("/{agent_type}", response_model=AgentStatusResponse)
async def get_agent_info(
    agent_type: str,
    current_user: User = Depends(get_current_active_user)
):
    """Get information about a specific agent"""
    
    agent = AGENTS.get(agent_type)
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Agent type '{agent_type}' not found"
        )
    
    return AgentStatusResponse(**agent.get_info())


@router.post("/execute", response_model=AgentTaskResponse)
async def execute_agent(
    request: AgentTaskRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Execute an agent task"""
    
    # Validate agent type
    if request.agent_type not in AGENTS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unknown agent type: {request.agent_type}"
        )
    
    # Create task record
    task = Task(
        user_id=current_user.id,
        name=f"{request.agent_type} task",
        description=f"Execute {request.agent_type} agent",
        agent_type=request.agent_type,
        status=TaskStatus.PENDING,
        priority=TaskPriority[request.priority.upper()],
        input_data=request.input_data,
        scheduled_for=request.scheduled_for
    )
    
    db.add(task)
    db.commit()
    db.refresh(task)
    
    # Execute in background
    background_tasks.add_task(
        execute_agent_task,
        task.id,
        request.agent_type,
        request.input_data,
        db
    )
    
    return AgentTaskResponse(
        task_id=task.id,
        agent_type=request.agent_type,
        status=task.status.value,
        message="Task created and queued for execution"
    )


@router.post("/execute-sync", response_model=Dict[str, Any])
async def execute_agent_sync(
    request: AgentTaskRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Execute an agent task synchronously (wait for result)"""
    
    # Validate agent type
    agent = AGENTS.get(request.agent_type)
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unknown agent type: {request.agent_type}"
        )
    
    # Create task record
    task = Task(
        user_id=current_user.id,
        name=f"{request.agent_type} task",
        description=f"Execute {request.agent_type} agent",
        agent_type=request.agent_type,
        status=TaskStatus.RUNNING,
        priority=TaskPriority[request.priority.upper()],
        input_data=request.input_data,
        started_at=datetime.utcnow()
    )
    
    db.add(task)
    db.commit()
    db.refresh(task)
    
    try:
        # Execute agent
        result = await agent.run(request.input_data)
        
        # Update task
        task.status = TaskStatus.COMPLETED if result.get("success") else TaskStatus.FAILED
        task.output_data = result
        task.completed_at = datetime.utcnow()
        
        if not result.get("success"):
            task.error_message = result.get("error", "Unknown error")
        
        db.commit()
        
        return {
            "task_id": task.id,
            "result": result
        }
        
    except Exception as e:
        task.status = TaskStatus.FAILED
        task.error_message = str(e)
        task.completed_at = datetime.utcnow()
        db.commit()
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Agent execution failed: {str(e)}"
        )
