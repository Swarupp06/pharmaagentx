"""
Pharma Agent - Fulfillment Agent
"""
import logging
import httpx
from datetime import datetime
from app.agents.base_agent import BaseAgent, AgentContext
from app.models.warehouse_log import WarehouseLog
from app.config import settings

logger = logging.getLogger(__name__)


class FulfillmentAgent(BaseAgent):
    """
    Final step for approved orders.
    1. Triggers warehouse mock webhook.
    2. Logs webhook payload to WarehouseLogs.
    3. Triggers mock email/WhatsApp.
    """
    def __init__(self, db):
        super().__init__(name="fulfillment_agent", db=db)
        
    def execute(self, context: AgentContext) -> AgentContext:
        if not context.inventory_approved or not context.order_id:
            return context

        logger.info(f"FulfillmentAgent: Processing order {context.order_id}")
        
        # 1. Build Webhook Payload
        payload = {
            "order_id": context.order_id,
            "items": context.enriched_items,
            "delivery_address": "Default Mock Address, Patient-01",
        }
        
        url = f"{settings.WAREHOUSE_API_URL}/warehouse/dispatch"
        
        # 2. Call Warehouse Webhook
        try:
            with httpx.Client(timeout=10.0) as client:
                resp = client.post(url, json=payload)
                resp.raise_for_status()
                warehouse_data = resp.json()
                context.warehouse_order_id = warehouse_data.get("warehouse_order_id")
                status = "dispatched"
                logger.info(f"Warehouse accepted: {context.warehouse_order_id}")
        except Exception as exc:
            logger.error(f"Warehouse webhook failed: {exc}")
            status = "failed"
            warehouse_data = {"error": str(exc)}
            
        # 3. Write Audit Log
        try:
            wh_log = WarehouseLog(
                order_id=context.order_id,
                webhook_payload=str(payload),
                response_body=str(warehouse_data),
                status=status
            )
            self.db.add(wh_log)
            self.db.commit()
        except Exception as log_exc:
            logger.error(f"Failed to save WarehouseLog: {log_exc}")
            self.db.rollback()
            
        # 4. Mock notifications (logging to a file usually handled by an email service)
        from app.services.email_service import EmailService
        from app.services.whatsapp_service import WhatsAppService
        
        EmailService.send_order_confirmation("patient@example.com", context.order_id)
        WhatsAppService.send_order_confirmation("+1234567890", context.order_id)

        return context
