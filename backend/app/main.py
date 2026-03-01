from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os

# ===============================
# Load Environment Variables
# ===============================

load_dotenv()

# ===============================
# Database Setup
# ===============================

from backend.app.core.database import engine, Base
import backend.app.models  # Ensures all models are registered

# ===============================
# Import Scheduler
# ===============================

from backend.app.core.scheduler import start_scheduler, shutdown_scheduler

# ===============================
# Import API Routers
# ===============================

from backend.app.api import refill
from backend.app.api import patient_dashboard
from backend.app.api import admin_analytics
from backend.app.api import auth
from backend.app.api import medical_history_routes
from backend.app.api import ai_context
from backend.app.api import agent_routes
from backend.app.api import warehouse
from backend.app.api import explainability
from backend.app.api import mitigation
from backend.app.api import mitigation_execution
from backend.app.api import system_mode
from backend.app.api import admin_mitigation
from backend.app.api import integrity_router
from backend.app.api import certification

# 🔥 NEW: Webhook Router
from backend.app.api.webhooks import router as webhook_router

# ===============================
# Create FastAPI App
# ===============================

app = FastAPI(
    title="PharmaAgentX",
    version="2.8.0",
    description="Agentic AI-powered Pharmacy Backend with Autonomous Tool Execution, Safety Enforcement, Refill Intelligence & Observability"
)

# ===============================
# CORS Middleware
# ===============================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ===============================
# Register Routers
# ===============================

app.include_router(refill.router)
app.include_router(patient_dashboard.router)
app.include_router(admin_analytics.router)
app.include_router(auth.router)
app.include_router(medical_history_routes.router)
app.include_router(ai_context.router)
app.include_router(agent_routes.router)
app.include_router(warehouse.router)

# 🔥 Webhook Router Registration
app.include_router(webhook_router, prefix="/webhooks", tags=["Webhooks"])

app.include_router(explainability.router, prefix="/explain", tags=["Explainability"])
app.include_router(mitigation.router, prefix="/mitigation", tags=["Mitigation"])
app.include_router(
    mitigation_execution.router,
    prefix="/mitigation-execute",
    tags=["Mitigation Execution"]
)
app.include_router(system_mode.router)
app.include_router(admin_mitigation.router)
app.include_router(integrity_router.router)
app.include_router(
    certification.router,
    prefix="/system",
    tags=["Enterprise Certification"]
)

# ===============================
# Create Database Tables
# ===============================

Base.metadata.create_all(bind=engine)

# ===============================
# Scheduler Startup / Shutdown
# ===============================

@app.on_event("startup")
def startup_event():
    start_scheduler()


@app.on_event("shutdown")
def shutdown_event():
    shutdown_scheduler()


# ===============================
# Root Endpoint
# ===============================

@app.get("/")
def root():
    return {
        "message": "PharmaAgentX Agentic Backend Running",
        "version": "2.8.0",
        "llm_provider": os.getenv("LLM_PROVIDER"),
        "voice_enabled": True,
        "real_world_tool_execution": True,
        "warehouse_webhook": "active",
        "notification_system": "active",
        "predictive_refill_engine": "enabled",
        "safety_enforcement": "enabled",
        "observability": "enabled",
        "status": "healthy"
    }