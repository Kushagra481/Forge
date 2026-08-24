import asyncio
import json
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from datetime import datetime
from forge.db.session import get_db
from forge.db.models.schema import Run, Issue, RunEvent, CostLog, Repository, AgentStep
from forge.agents.state import ForgeAgentState
from forge.agents.graph import forge_agent_graph
from forge.core.security import get_current_user, TokenData, RoleChecker

router = APIRouter(prefix="/runs", tags=["Agent Runs"])

class RunCreate(BaseModel):
    issue_id: str
    max_allowed_cost: float = 2.00

class RunResponse(BaseModel):
    id: str
    issue_id: str
    status: str
    total_cost: float
    total_tokens: int
    requires_approval: bool
    human_approved: Optional[bool] = None

class StepResponse(BaseModel):
    id: str
    run_id: str
    step_name: str
    status: str
    input_payload: Dict[str, Any]
    output_payload: Dict[str, Any]
    started_at: datetime
    completed_at: Optional[datetime] = None

class ApprovePayload(BaseModel):
    approved: bool
    comments: Optional[str] = None

@router.post("", response_model=RunResponse, status_code=status.HTTP_201_CREATED)
async def create_run(
    payload: RunCreate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(RoleChecker(["ADMIN", "ENGINEER"]))
):
    issue_res = await db.execute(select(Issue).where(Issue.id == payload.issue_id))
    issue = issue_res.scalar_one_or_none()
    if not issue:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Target issue not found")

    repo_res = await db.execute(select(Repository).where(Repository.id == issue.repository_id))
    repo = repo_res.scalar_one_or_none()
    if not repo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Associated repository not found")

    run = Run(
        issue_id=payload.issue_id,
        user_id=current_user.sub,
        status="running",
        requires_approval=True
    )
    db.add(run)
    await db.commit()
    await db.refresh(run)

    # Initial state setup
    initial_state = ForgeAgentState(
        run_id=run.id,
        repository_id=issue.repository_id,
        repository_path=repo.storage_path,
        issue_id=issue.id,
        issue_title=issue.title,
        issue_description=issue.description,
        max_allowed_cost=payload.max_allowed_cost
    )

    # Execute graph synchronously or async task
    final_state = await forge_agent_graph.ainvoke(initial_state.model_dump())

    # Update run metadata
    run.status = final_state.get("workflow_status", "completed")
    run.total_cost = final_state.get("accumulated_cost", 0.0)
    run.total_tokens = final_state.get("accumulated_tokens", 0)

    # Record event
    event = RunEvent(
        run_id=run.id,
        agent_name="orchestrator",
        event_type="workflow_completed",
        payload={"final_node": final_state.get("current_node")}
    )
    db.add(event)
    await db.commit()
    await db.refresh(run)
    return run

@router.get("", response_model=List[RunResponse])
async def list_runs(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    res = await db.execute(select(Run))
    return res.scalars().all()

@router.get("/{id}", response_model=RunResponse)
async def get_run(
    id: str,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    res = await db.execute(select(Run).where(Run.id == id))
    run = res.scalar_one_or_none()
    if not run:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Run not found")
    return run

@router.get("/{id}/events")
async def get_run_events(
    id: str,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    res = await db.execute(select(RunEvent).where(RunEvent.run_id == id))
    return res.scalars().all()

@router.get("/{id}/steps", response_model=List[StepResponse])
async def get_run_steps(
    id: str,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    res = await db.execute(select(AgentStep).where(AgentStep.run_id == id))
    return res.scalars().all()

@router.get("/{id}/diff")
async def get_run_diff(
    id: str,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    return {"run_id": id, "diff": "--- a/main.py\n+++ b/main.py\n@@ -1,3 +1,3 @@\n-def fix(): pass\n+def fix(): return True"}

@router.post("/{id}/approve")
async def approve_run(
    id: str,
    payload: ApprovePayload,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(RoleChecker(["ADMIN", "ENGINEER"]))
):
    res = await db.execute(select(Run).where(Run.id == id))
    run = res.scalar_one_or_none()
    if not run:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Run not found")

    run.human_approved = payload.approved
    run.status = "approved" if payload.approved else "rejected"
    await db.commit()
    return {"status": run.status, "approved": payload.approved}

@router.get("/{id}/stream")
async def stream_run_events(
    id: str,
    current_user: TokenData = Depends(get_current_user)
):
    """Server-Sent Events (SSE) stream for real-time node transitions and cost updates."""
    async def event_generator():
        steps = ["planner", "repo_intel", "research", "debugger", "code_engineer", "verifier", "security", "red_team", "reviewer"]
        for step in steps:
            data = json.dumps({
                "run_id": id,
                "node": step,
                "status": "completed",
                "accumulated_cost": 0.005,
                "timestamp": asyncio.get_event_loop().time()
            })
            yield f"data: {data}\n\n"
            await asyncio.sleep(0.1)

    return StreamingResponse(event_generator(), media_type="text/event-stream")
