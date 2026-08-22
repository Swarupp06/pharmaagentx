"""
Pharma Agent - Pipeline Orchestrator
"""
import logging
from sqlalchemy.orm import Session

from app.services.langfuse_service import start_trace, end_trace
from app.agents.base_agent import AgentContext
from app.agents.conversation_agent import ConversationAgent
from app.agents.policy_agent import PolicyAgent
from app.agents.inventory_agent import InventoryAgent
from app.agents.fulfillment_agent import FulfillmentAgent

logger = logging.getLogger(__name__)


class Orchestrator:
    """
    Manages the sequential execution of the True Multi-Agent Pipeline.
    Initializes the unified AgentContext, wraps the entire flow in a
    Langfuse trace, and handles handoffs.
    """
    def __init__(self, db: Session):
        self.db = db
        self.conversation_agent = ConversationAgent(db)
        self.policy_agent = PolicyAgent(db)
        self.inventory_agent = InventoryAgent(db)
        self.fulfillment_agent = FulfillmentAgent(db)

    def process_message(self, user_id: int, session_id: str, raw_message: str) -> AgentContext:
        """
        Runs the full multi-agent pipeline from text to warehouse dispatch.
        """
        logger.info(f"Orchestrator: Pipeline started for user {user_id}")
        
        # 1. Initialize Context
        context = AgentContext(
            user_id=user_id,
            session_id=session_id,
            raw_message=raw_message
        )
        
        # 2. Start global Langfuse trace
        trace = start_trace(
            name="pharma_agent_pipeline",
            user_id=user_id,
            session_id=session_id,
            metadata={"source": "api_chat"}
        )
        context.trace_context = trace
        
        try:
            # 3. Execution Pipeline Sequence
            
            # Agent 1: Conversational Extraction
            context = self.conversation_agent.run(context)
            
            # Agent 2: Policy & Safety
            context = self.policy_agent.run(context)
            
            # Final Reply Generator (we decouple this so we can reply even if failed)
            reply = ""
            if context.intent == "order" or context.intent == "refill":
                if context.policy_approved:
                    # Agent 3: Inventory Deduction
                    context = self.inventory_agent.run(context)
                    
                    if context.inventory_approved:
                        # Agent 4: Fulfillment & Dispatch
                        context = self.fulfillment_agent.run(context)
                        reply = (
                            f"Order confirmed successfully (Order #{context.order_id}). "
                            f"It has been dispatched to the warehouse (WH-{context.warehouse_order_id}). "
                            "You will receive email and WhatsApp notifications shortly."
                        )
                    else:
                        reply = f"I cannot process your order due to inventory issues: {' '.join(context.inventory_notes)}"
                else:
                    reply = f"Your order was rejected by our Policy Agent for safety reasons: {' '.join(context.policy_reasons)}"
            
            elif context.intent == "allergy_check":
                reply = "Sure, I can help with allergy questions. What medicine are you asking about?"
            elif context.intent == "info":
                reply = "I can provide information on medications, dosages, and interactions."
            else:
                reply = "I didn't quite catch that. Would you like to order medication, get a refill, or ask a question?"
                
            context.final_reply = reply
            end_trace(context.trace_context, status="success")
            
        except Exception as exc:
            logger.error(f"Orchestrator pipeline failed: {exc}", exc_info=True)
            context.final_reply = "I apologize, but an internal system error occurred. Please try again later."
            end_trace(context.trace_context, status="error", error_msg=str(exc))
            
        return context
