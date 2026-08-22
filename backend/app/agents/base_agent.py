"""
Pharma Agent - Agent Framework Base
Provides the AgentContext object passed between agents and the BaseAgent class.
"""
import logging
import time
from typing import Dict, Any, Optional, List
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field

from app.services.groq_service import generate_response
from app.services.langfuse_service import log_span, log_generation, TraceContext

logger = logging.getLogger(__name__)


class ExtractedMedicine(BaseModel):
    name: str
    quantity: int = 1
    dosage: str = ""


class AgentContext(BaseModel):
    """
    The state payload passed sequentially through the True Multi-Agent pipeline.
    """
    user_id: int
    session_id: str
    raw_message: str
    
    # Trace context reference (not serialized, kept on instance via custom init or attached later)
    trace_context: Optional[Any] = None 
    
    # Appended by ConversationAgent
    intent: str = "unknown"
    extracted_medicines: List[ExtractedMedicine] = Field(default_factory=list)
    prescription_mentioned: bool = False
    
    # Appended by PolicyAgent
    policy_approved: bool = True
    policy_reasons: List[str] = Field(default_factory=list)
    allergy_conflict: bool = False
    
    # Appended by InventoryAgent
    inventory_approved: bool = True
    enriched_items: List[Dict[str, Any]] = Field(default_factory=list)
    inventory_notes: List[str] = Field(default_factory=list)
    
    # Appended by FulfillmentAgent
    order_id: Optional[int] = None
    warehouse_order_id: Optional[str] = None
    
    # Appended by Orchestrator or final agent
    final_reply: str = ""

    class Config:
        arbitrary_types_allowed = True


class BaseAgent:
    """
    Abstract Base Class for all pipeline agents.
    Enforces a strict `.run()` signature and automatic Langfuse span logging.
    """
    
    def __init__(self, name: str, db: Session):
        self.name = name
        self.db = db

    def run(self, context: AgentContext) -> AgentContext:
        """
        Execute the agent's logic on the context.
        Automatically wraps `.execute()` in a Langfuse span.
        """
        logger.info(f"▶️ Agent '{self.name}' executing...")
        
        # 1. Capture input state for trace
        input_data = context.model_dump(exclude={"trace_context"})
        start_time = time.time()
        
        # 2. Run implementation
        try:
            updated_context = self.execute(context)
            level = "DEFAULT"
            status_msg = "success"
        except Exception as exc:
            logger.error(f"❌ Agent '{self.name}' crashed: {exc}", exc_info=True)
            # Make sure we propagate the error up
            raise exc

        # 3. Capture output state for trace
        output_data = updated_context.model_dump(exclude={"trace_context"})
        
        # 4. Log span
        if updated_context.trace_context:
            log_span(
                trace_context=updated_context.trace_context,
                agent_name=self.name,
                input_data=input_data,
                output_data=output_data,
                level=level
            )
            
        duration = time.time() - start_time
        logger.info(f"✅ Agent '{self.name}' completed in {duration:.2f}s.")
        return updated_context

    def execute(self, context: AgentContext) -> AgentContext:
        """
        Implementation logic per agent. Must be overridden.
        Takes current state and mutates/returns it.
        """
        raise NotImplementedError("Agents must implement the execute() method.")
        
    def call_llm(
        self, 
        context: AgentContext, 
        system_prompt: str, 
        user_prompt: str, 
        expect_json: bool = False
    ) -> Dict[str, Any]:
        """
        Helper to call Groq LLaMA3 and automatically log the generation to Langfuse.
        """
        logger.debug(f"{self.name} calling Groq LLM...")
        result = generate_response(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            expect_json=expect_json
        )
        
        if context.trace_context and not result.get("error"):
            log_generation(
                trace_context=context.trace_context,
                agent_name=self.name,
                prompt=f"System: {system_prompt}\nUser: {user_prompt}",
                completion=result["raw_response"],
                model=settings.GROQ_MODEL,
                usage=result["usage"]
            )
            
        return result
