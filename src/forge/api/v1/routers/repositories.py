from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from forge.db.session import get_db
from forge.db.models.schema import Repository
from forge.core.security import get_current_user, TokenData, RoleChecker

router = APIRouter(prefix="/repositories", tags=["Repositories"])

class RepositoryCreate(BaseModel):
    name: str
    git_url: str
    default_branch: str = "main"
    storage_path: str = "./storage_data/repo"

class RepositoryResponse(BaseModel):
    id: str
    name: str
    git_url: str
    default_branch: str
    storage_path: str

import os

@router.post("", response_model=RepositoryResponse, status_code=status.HTTP_201_CREATED)
async def create_repository(
    payload: RepositoryCreate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(RoleChecker(["ADMIN", "ENGINEER"]))
):
    repo = Repository(
        name=payload.name,
        git_url=payload.git_url,
        default_branch=payload.default_branch,
        storage_path=payload.storage_path
    )
    # Ensure storage directory exists
    os.makedirs(repo.storage_path, exist_ok=True)
    
    db.add(repo)
    await db.commit()
    await db.refresh(repo)
    return repo

@router.get("", response_model=List[RepositoryResponse])
async def list_repositories(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    result = await db.execute(select(Repository))
    return result.scalars().all()

@router.get("/{id}", response_model=RepositoryResponse)
async def get_repository(
    id: str,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    result = await db.execute(select(Repository).where(Repository.id == id))
    repo = result.scalar_one_or_none()
    if not repo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Repository not found")
    return repo

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_repository(
    id: str,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(RoleChecker(["ADMIN", "ENGINEER"]))
):
    result = await db.execute(select(Repository).where(Repository.id == id))
    repo = result.scalar_one_or_none()
    if not repo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Repository not found")
    await db.delete(repo)
    await db.commit()
    return None
