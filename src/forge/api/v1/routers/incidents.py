from typing import List
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from forge.core.security import get_current_user, TokenData

router = APIRouter(prefix="/incidents", tags=["Incidents"])

class IncidentResponse(BaseModel):
    id: str
    service_name: str
    severity: str
    summary: str
    status: str

@router.get("", response_model=List[IncidentResponse])
async def list_incidents(current_user: TokenData = Depends(get_current_user)):
    return [
        IncidentResponse(
            id="inc-101",
            service_name="payment-gateway",
            severity="HIGH",
            summary="NullPointerException during token validation",
            status="investigating"
        )
    ]
