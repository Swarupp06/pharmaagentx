"""
Pharma Agent - Revised Database Configuration
Supports 8 normalized medical-grade tables.
"""
from sqlalchemy import create_engine, event
from sqlalchemy.orm import declarative_base, sessionmaker
import logging

logger = logging.getLogger(__name__)

SQLALCHEMY_DATABASE_URL = "sqlite:///./pharma_agent.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    echo=False,
)

# SQLite performance pragmas
@event.listens_for(engine, "connect")
def _set_pragmas(dbapi_conn, _):
    cur = dbapi_conn.cursor()
    cur.execute("PRAGMA journal_mode=WAL")
    cur.execute("PRAGMA foreign_keys=ON")
    cur.execute("PRAGMA synchronous=NORMAL")
    cur.execute("PRAGMA cache_size=-64000")   # 64 MB page cache
    cur.close()

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def create_all_tables():
    """Import every model so SQLAlchemy registers it, then create tables."""
    from app.models import user, medicine, order, order_item  # noqa
    from app.models import medical_record, chat_log           # noqa
    from app.models import refill_prediction, warehouse_log   # noqa
    Base.metadata.create_all(bind=engine)
    logger.info("✅ All 8 tables created / verified.")
