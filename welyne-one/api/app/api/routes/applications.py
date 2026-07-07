"""
POST /applications/upload | GET /applications | GET /applications/{id}
POST /applications/{id}/validate-decline* (porte humaine — spec §7, §6/A0)
"""
import uuid

from fastapi import APIRouter, Depends, HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import CurrentUser, require_role
from app.core.database import get_db
from app.core.security import Role
from app.models.core import Application
from app.models.enums import ApplicationStatus, LEGAL_TRANSITIONS
from app.models.score import Score

router = APIRouter(prefix="/applications", tags=["applications"])


@router.post("/upload", status_code=status.HTTP_202_ACCEPTED)
async def upload_application(job_id: uuid.UUID, file: UploadFile) -> dict:
    """
    Réceptionne un CV : stocke le fichier, crée l'application en statut RECEIVED,
    puis enqueue la tâche Celery de parsing (A3). Le worker gère la suite via A0.
    TODO (Phase 1) : stockage réel du fichier (volume/S3) + enqueue Celery task 'parse_cv'.
    """
    return {
        "message": "Réceptionné — parsing en file d'attente",
        "filename": file.filename,
        "job_id": str(job_id),
    }


@router.get("")
async def list_applications(
    db: AsyncSession = Depends(get_db),
    job: uuid.UUID | None = None,
    status_filter: ApplicationStatus | None = None,
    min_score: int | None = None,
) -> list[dict]:
    query = select(Application)
    if job is not None:
        query = query.where(Application.job_id == job)
    if status_filter is not None:
        query = query.where(Application.status == status_filter)
    result = await db.execute(query)
    apps = result.scalars().all()
    return [
        {"id": str(a.id), "job_id": str(a.job_id), "status": a.status, "source": a.source}
        for a in apps
    ]


@router.get("/{application_id}")
async def get_application(application_id: uuid.UUID, db: AsyncSession = Depends(get_db)) -> dict:
    app_ = await db.get(Application, application_id)
    if app_ is None:
        raise HTTPException(status_code=404, detail="Candidature introuvable")

    result = await db.execute(select(Score).where(Score.application_id == application_id))
    scores = result.scalars().all()

    return {
        "id": str(app_.id),
        "status": app_.status,
        "stage_history": app_.stage_history,
        "scores": [{"total": s.total, "verdict": s.verdict} for s in scores],
    }


@router.post("/{application_id}/validate-decline")
async def validate_decline(
    application_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(require_role(Role.ADMIN, Role.RECRUTEUR)),
) -> dict:
    """
    Porte humaine obligatoire (spec §7) : seul un clic recruteur permet de passer
    DECLINE_PENDING -> DECLINED, ce qui déclenche l'envoi du template de rejet (A7).
    """
    app_ = await db.get(Application, application_id)
    if app_ is None:
        raise HTTPException(status_code=404, detail="Candidature introuvable")

    if app_.status != ApplicationStatus.DECLINE_PENDING:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Transition illégale depuis {app_.status}",
        )

    app_.status = ApplicationStatus.DECLINED
    # TODO (Phase 2) : écrire audit_log + enqueue Celery task 'send_decline_email' (A7)
    await db.commit()
    return {"id": str(app_.id), "status": app_.status}
