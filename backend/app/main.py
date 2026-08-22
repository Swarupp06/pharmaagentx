"""
Pharma Agent - FastAPI Application Entry Point
============================================
Startup sequence:
  1. Create all DB tables
  2. Load medicines from Excel
  3. Initialize default stock
  4. Start APScheduler for daily prediction agent
Middleware: CORS, Request logging
Routes: Auth, Patient, Admin, Chat, Upload
Langfuse: Flushed on shutdown
"""
import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from app.config import settings
from app.database import create_all_tables, SessionLocal
from app.utils.excel_loader import load_medicines_from_excel
from app.utils.stock_initializer import initialize_stock
from app.utils.init_admin import create_default_admin
from app.models.medicine import Medicine
from app.services.langfuse_service import shutdown as langfuse_shutdown

# ── Configure logging ────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG else logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("pharma_agent")

# ── Scheduler ────────────────────────────────────────────────────────────────
scheduler = BackgroundScheduler(timezone="UTC")


def run_prediction_job():
    """APScheduler job: run prediction agent for all patients."""
    db = SessionLocal()
    try:
        from app.agents.prediction_agent import PredictionAgent
        agent = PredictionAgent(db)
        agent.run_for_all_patients()
        logger.info("⏰ Scheduled prediction job completed.")
    except Exception as exc:
        logger.error(f"Prediction job failed: {exc}")
    finally:
        db.close()


# ── Lifespan (startup/shutdown) ───────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    # ── STARTUP ──────────────────────────────────────────────────────────────
    logger.info("🚀 Pharma Agent backend starting up...")

    # Ensure upload dirs exist
    os.makedirs(os.path.join(settings.UPLOAD_DIR, "prescriptions"), exist_ok=True)
    os.makedirs(os.path.join(settings.UPLOAD_DIR, "allergies"), exist_ok=True)
    os.makedirs("logs", exist_ok=True)

    # 1. Create DB tables
    create_all_tables()

    # 2. Load medicine data from Excel & init Admin
    db = SessionLocal()
    try:
        # Check if empty, run loaders
        if db.query(Medicine).count() == 0:
            logger.info("Medicines table is empty, running initialization scripts...")
            load_medicines_from_excel(db)
            initialize_stock(db)
            
        create_default_admin(db)
        
        # Verify and Log total count
        med_count = db.query(Medicine).count()
        logger.info(f"Total medicines natively available in DB: {med_count}")
    finally:
        db.close()

    # 3. Start prediction scheduler
    scheduler.add_job(
        run_prediction_job,
        CronTrigger(
            hour=settings.PREDICTION_CRON_HOUR,
            minute=settings.PREDICTION_CRON_MINUTE,
        ),
        id="daily_prediction",
        name="Daily Refill Prediction",
        replace_existing=True,
    )
    scheduler.start()
    logger.info(
        f"⏰ Prediction scheduler started "
        f"(daily at {settings.PREDICTION_CRON_HOUR:02d}:{settings.PREDICTION_CRON_MINUTE:02d} UTC)."
    )

    logger.info("✅ Pharma Agent is ready. Docs at /docs")
    yield

    # ── SHUTDOWN ──────────────────────────────────────────────────────────────
    logger.info("🛑 Pharma Agent shutting down...")
    scheduler.shutdown(wait=False)
    langfuse_shutdown()
    logger.info("✅ Shutdown complete.")


# ── FastAPI app ───────────────────────────────────────────────────────────────
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "🏥 Pharma Agent AI — Hackathon-grade multi-agent pharmacy management backend. "
        "Features: conversational ordering, prescription validation, allergy detection, "
        "predictive refill intelligence, Langfuse observability."
    ),
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# ── CORS ──────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Request logging middleware ─────────────────────────────────────────────────
@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger.info(f"→ {request.method} {request.url.path}")
    response = await call_next(request)
    logger.info(f"← {response.status_code} {request.url.path}")
    return response


# ── Global exception handler ───────────────────────────────────────────────────
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception at {request.url.path}: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal server error occurred. Please try again later."},
    )


# ── Routes ────────────────────────────────────────────────────────────────────
from app.routes.auth_routes import router as auth_router
from app.routes.patient_routes import router as patient_router
from app.routes.admin_routes import router as admin_router
from app.routes.chat_routes import router as chat_router
from app.routes.upload_routes import router as upload_router

app.include_router(auth_router)
app.include_router(patient_router)
app.include_router(admin_router)
app.include_router(chat_router)
app.include_router(upload_router)


# ── Health check ───────────────────────────────────────────────────────────────
@app.get("/", tags=["Health"])
def root():
    return {
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "ok",
        "docs": "/docs",
    }


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "healthy", "scheduler_running": scheduler.running}
