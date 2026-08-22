"""
Pharma Agent - Mock Email Notification Service
Logs emails locally; replace SMTP_HOST/credentials for production.
"""
import logging
import os
from datetime import datetime
from app.config import settings

logger = logging.getLogger(__name__)


def _log_notification(channel: str, recipient: str, subject: str, body: str):
    """Append notification to the log file."""
    os.makedirs(os.path.dirname(settings.NOTIFICATION_LOG_FILE), exist_ok=True)
    entry = (
        f"[{datetime.utcnow().isoformat()}] [{channel.upper()}] "
        f"TO={recipient} | SUBJECT={subject}\n{body}\n{'─'*60}\n"
    )
    try:
        with open(settings.NOTIFICATION_LOG_FILE, "a", encoding="utf-8") as f:
            f.write(entry)
    except Exception as exc:
        logger.warning(f"Could not write notification log: {exc}")


def send_order_confirmation(email: str, patient_name: str, order_id: int, total: float) -> bool:
    """Mock: Send order confirmation email."""
    if not settings.MOCK_EMAIL_ENABLED:
        return False

    subject = f"✅ Order #{order_id} Confirmed – Pharma Agent"
    body = (
        f"Dear {patient_name},\n\n"
        f"Your order #{order_id} has been confirmed.\n"
        f"Total Amount: ₹{total:.2f}\n\n"
        f"We will notify you once it is dispatched.\n\n"
        f"Regards,\nPharma Agent AI"
    )
    _log_notification("email", email, subject, body)
    logger.info(f"📧 Mock email sent to {email} for order #{order_id}")
    return True


def send_refill_reminder(email: str, patient_name: str, medicine_name: str, days_left: int) -> bool:
    """Mock: Send refill reminder email."""
    if not settings.MOCK_EMAIL_ENABLED:
        return False

    subject = f"⏰ Refill Reminder: {medicine_name}"
    body = (
        f"Dear {patient_name},\n\n"
        f"You have approximately {days_left} days of {medicine_name} remaining.\n"
        f"Please place a refill order to avoid running out.\n\n"
        f"Regards,\nPharma Agent AI"
    )
    _log_notification("email", email, subject, body)
    logger.info(f"📧 Refill reminder email sent to {email} for {medicine_name}")
    return True


def send_order_rejected(email: str, patient_name: str, order_id: int, reason: str) -> bool:
    """Mock: Send order rejection email."""
    if not settings.MOCK_EMAIL_ENABLED:
        return False

    subject = f"❌ Order #{order_id} Rejected – Pharma Agent"
    body = (
        f"Dear {patient_name},\n\n"
        f"Your order #{order_id} could not be processed.\n"
        f"Reason: {reason}\n\n"
        f"Please contact support if you need assistance.\n\n"
        f"Regards,\nPharma Agent AI"
    )
    _log_notification("email", email, subject, body)
    return True

class EmailService:
    @staticmethod
    def send_welcome_email(email: str, patient_name: str) -> bool:
        if not settings.MOCK_EMAIL_ENABLED:
            return False
            
        subject = "🎉 Welcome to Pharma Agent!"
        body = (
            f"Dear {patient_name},\n\n"
            f"Thank you for registering with Pharma Agent AI.\n"
            f"You can now chat with our AI to order medicines or check your health score.\n\n"
            f"Regards,\nPharma Agent AI"
        )
        _log_notification("email", email, subject, body)
        logger.info(f"📧 Mock welcome email sent to {email}")
        return True
