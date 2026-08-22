"""
Pharma Agent - Mock WhatsApp Notification Service
Logs WhatsApp messages locally; replace with Twilio/Meta API for production.
"""
import logging
from datetime import datetime
from app.config import settings
from app.services.email_service import _log_notification

logger = logging.getLogger(__name__)


def send_whatsapp_order_confirmed(phone: str, patient_name: str, order_id: int) -> bool:
    """Mock: WhatsApp order confirmation."""
    if not settings.MOCK_WHATSAPP_ENABLED:
        return False
    body = f"✅ Hi {patient_name}! Your Pharma Agent order #{order_id} is confirmed. We'll dispatch it shortly."
    _log_notification("whatsapp", phone, "Order Confirmed", body)
    logger.info(f"📱 Mock WhatsApp sent to {phone} for order #{order_id}")
    return True


def send_whatsapp_refill_reminder(phone: str, patient_name: str, medicine_name: str, days_left: int) -> bool:
    """Mock: WhatsApp refill reminder."""
    if not settings.MOCK_WHATSAPP_ENABLED:
        return False
    body = (
        f"⏰ Hi {patient_name}! You have ~{days_left} days of *{medicine_name}* left. "
        f"Reply YES to auto-refill or open Pharma Agent to order."
    )
    _log_notification("whatsapp", phone, "Refill Reminder", body)
    logger.info(f"📱 WhatsApp refill reminder sent to {phone}")
    return True


def send_whatsapp_order_rejected(phone: str, patient_name: str, order_id: int, reason: str) -> bool:
    """Mock: WhatsApp rejection notice."""
    if not settings.MOCK_WHATSAPP_ENABLED:
        return False
    body = f"❌ Hi {patient_name}! Order #{order_id} was rejected. Reason: {reason}. Contact support for help."
    _log_notification("whatsapp", phone, "Order Rejected", body)
    return True


class WhatsAppService:
    @staticmethod
    def send_welcome_message(phone: str, patient_name: str) -> bool:
        if not settings.MOCK_WHATSAPP_ENABLED:
            return False
            
        body = f"👋 Hello {patient_name}! Welcome to Pharma Agent AI. Text us here to refill prescriptions or check medicine stock instantly."
        _log_notification("whatsapp", phone, "Welcome", body)
        logger.info(f"📱 Mock welcome WhatsApp sent to {phone}")
        return True

