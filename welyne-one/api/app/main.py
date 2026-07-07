"""
Point d'entrée FastAPI — Welyne One / Agent IA RH.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import applications, auth, health, jobs
from app.core.config import get_settings

settings = get_settings()

app = FastAPI(
    title="Welyne One — Agent IA RH",
    description="API de la plateforme de recrutement multi-agents.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(auth.router)
app.include_router(jobs.router)
app.include_router(applications.router)
