from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from ..db import get_db
from .. import models
from ..schemas import UserCreate, UserOut

router = APIRouter()


@router.post("/", response_model=UserOut)
async def create_user(payload: UserCreate, db: AsyncSession = Depends(get_db)):
    u = models.User(email=payload.email, full_name=payload.full_name, role=payload.role, org_unit=payload.org_unit, location=payload.location)
    db.add(u)
    await db.commit()
    await db.refresh(u)
    return u


@router.get("/", response_model=list[UserOut])
async def list_users(db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(models.User))
    return res.scalars().all()