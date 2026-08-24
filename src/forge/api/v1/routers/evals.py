from typing import List
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from forge.core.security import get_current_user, TokenData

router = APIRouter(prefix="/evaluations", tags=["Evaluations"])

class EvaluationResponse(BaseModel):
    id: str
    name: str
    issue_count: int
    resolution_rate: float
    avg_cost: float

@router.get("", response_model=List[EvaluationResponse])
async def list_evaluations(current_user: TokenData = Depends(get_current_user)):
    return [
        EvaluationResponse(
            id="eval-001",
            name="SWE-bench Lite Baseline",
            issue_count=50,
            resolution_rate=84.0,
            avg_cost=0.042
        )
    ]

@router.post("")
async def create_evaluation(current_user: TokenData = Depends(get_current_user)):
    return {"status": "started", "evaluation_id": "eval-002"}
