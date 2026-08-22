"""
Utility to create the default Admin user on system startup.
"""
import logging
from sqlalchemy.orm import Session
from app.models.user import User
from app.core.security import get_password_hash

logger = logging.getLogger(__name__)


def create_default_admin(db: Session):
    """
    Ensure the system always has at least one admin account.
    """
    admin_email = "admin@pharmaai.com"
    
    admin = db.query(User).filter(User.email == admin_email).first()
    if not admin:
        logger.info("Initializing default Admin user...")
        hashed_password = get_password_hash("Admin@123")
        
        default_admin = User(
            patient_code="ADM-001",
            name="System Admin",
            email=admin_email,
            password_hash=hashed_password,
            role="admin",
            is_active=True,
            health_score=100
        )
        db.add(default_admin)
        db.commit()
        logger.info(f"✅ Default Admin created: {admin_email}")
    else:
        logger.debug("Default Admin already exists.")
