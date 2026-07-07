"""
Application Celery — exécute les tâches de fond : parsing de lots de CV,
exécutions d'agents (A0-A9), envois de messages (spec §3 "Jobs / file").
"""
import os

from celery import Celery

broker_url = os.environ.get("CELERY_BROKER_URL", "redis://redis:6379/0")
result_backend = os.environ.get("CELERY_RESULT_BACKEND", "redis://redis:6379/1")

celery_app = Celery("welyne_one", broker=broker_url, backend=result_backend)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    # Retries avec backoff exponentiel (3 tentatives) — spec §2.1
    task_acks_late=True,
    task_reject_on_worker_lost=True,
)

celery_app.autodiscover_tasks(["graphs"])
