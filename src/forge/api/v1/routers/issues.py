from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from forge.db.session import get_db
from forge.db.models.schema import Issue
from forge.core.security import get_current_user, TokenData, RoleChecker

router = APIRouter(prefix="/issues", tags=["Issues"])

class IssueCreate(BaseModel):
    repository_id: str
    title: str
    description: str

class IssueResponse(BaseModel):
    id: str
    repository_id: str
    title: str
    description: str
    status: str

@router.post("", response_model=IssueResponse, status_code=status.HTTP_201_CREATED)
async def create_issue(
    payload: IssueCreate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(RoleChecker(["ADMIN", "ENGINEER"]))
):
    issue = Issue(
        repository_id=payload.repository_id,
        title=payload.title,
        description=payload.description
    )
    db.add(issue)
    await db.commit()
    await db.refresh(issue)
    return issue

@router.get("", response_model=List[IssueResponse])
async def list_issues(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    result = await db.execute(select(Issue))
    return result.scalars().all()

@router.get("/{id}", response_model=IssueResponse)
async def get_issue(
    id: str,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    result = await db.execute(select(Issue).where(Issue.id == id))
    issue = result.scalar_one_or_none()
    if not issue:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Issue not found")
    return issue
