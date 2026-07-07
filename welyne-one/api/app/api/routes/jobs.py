"""
GET /jobs | POST /jobs | PATCH /jobs/{id}/weights | POST /jobs/{id}/publish*
(* = porte humaine, à implémenter en Phase 2 avec A0/interrupt())
"""
import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import CurrentUser, require_role
from app.core.database import get_db
from app.core.security import Role
from app.models.core import Job
from app.schemas.job_spec import JobSpec, Weights

router = APIRouter(prefix="/jobs", tags=["jobs"])


@router.get("")
async def list_jobs(db: AsyncSession = Depends(get_db)) -> list[dict]:
    result = await db.execute(select(Job))
    jobs = result.scalars().all()
    return [
        {"id": str(j.id), "title": j.title, "status": j.status, "created_at": j.created_at}
        for j in jobs
    ]


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_job(
    job_spec: JobSpec,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(require_role(Role.ADMIN, Role.RECRUTEUR)),
) -> dict:
    job = Job(
        title=job_spec.title,
        status="draft",
        job_spec=job_spec.model_dump(),
        weights=job_spec.weights.model_dump(),
        created_by=uuid.UUID(user.user_id),
    )
    db.add(job)
    await db.commit()
    await db.refresh(job)
    return {"id": str(job.id), "status": job.status}


@router.patch("/{job_id}/weights")
async def update_weights(
    job_id: uuid.UUID,
    weights: Weights,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(require_role(Role.ADMIN, Role.RECRUTEUR)),
) -> dict:
    job = await db.get(Job, job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Offre introuvable")
    job.weights = weights.model_dump()
    await db.commit()
    return {"id": str(job.id), "weights": job.weights}
