"""
Pharma Agent - Conversation Agent
"""
import logging
import difflib
from typing import Dict, Any, List
from app.models.medicine import Medicine
from app.agents.base_agent import BaseAgent, AgentContext, ExtractedMedicine

logger = logging.getLogger(__name__)

SYSTEM_PROMPT_TEMPLATE = """You are a clinical pharmacy AI assistant.

You must:
1. Identify the user intent strictly as one of: [order, refill, symptom, question, allergy_check, unknown]
   - "I have a fever/cold/pain" -> intent: symptom
   - "Refill my meds" -> intent: refill
   - "Order/need/want" + quantity -> intent: order
2. Match the medicine name strictly from this list (if mentioned):
{available_medicines}
3. Extract:
   - medicine_name (must exact match the list above)
   - quantity (default 1 if not mentioned)
   - dosage_frequency (e.g. "Twice daily", "As needed")

If the medicine is not in the list or cannot be deduced, leave medicine_name blank.

Return strictly in JSON format:
{{
  "intent": "<intent>",
  "medicines": [
    {{
      "name": "<medicine name>", 
      "quantity": <number_as_integer>, 
      "dosage": "<e.g. Once daily>"
    }}
  ],
  "prescription_mentioned": <true|false>,
  "confidence": <0.0-1.0>
}}
"""

class ConversationAgent(BaseAgent):
    """
    Parses natural language input using Groq to detect intent and extract medicines.
    First agent in the pipeline. Integrates explicit database matching and fuzzy logic.
    """
    def __init__(self, db):
        super().__init__(name="conversation_agent", db=db)
        
    def _get_available_medicines(self) -> List[str]:
        """Fetch all active medicine names from the database."""
        meds = self.db.query(Medicine.name).filter(Medicine.is_active == True).all()
        return [m[0] for m in meds]

    def _fuzzy_match_medicine(self, extracted_name: str, valid_names: List[str]) -> str:
        """Use difflib to find the closest valid medicine name."""
        if not extracted_name:
            return None
        
        # Case insensitive exact match first
        lower_valid = {n.lower(): n for n in valid_names}
        if extracted_name.lower() in lower_valid:
            return lower_valid[extracted_name.lower()]
            
        # Fuzzy match backup (similarity > 0.6)
        matches = difflib.get_close_matches(extracted_name, valid_names, n=1, cutoff=0.6)
        if matches:
            logger.info(f"🔍 Fuzzy Match: Resolved '{extracted_name}' -> '{matches[0]}'")
            return matches[0]
            
        logger.warning(f"❌ Fuzzy Match Failed: Could not resolve '{extracted_name}'")
        return None
        
    def execute(self, context: AgentContext) -> AgentContext:
        """Process user message and update context with exact matched entities."""
        
        valid_medicines = self._get_available_medicines()
        print("Medicine count:", len(valid_medicines))
        
        med_list_str = "\n".join([f" - {m}" for m in valid_medicines])
        
        prompt = SYSTEM_PROMPT_TEMPLATE.format(available_medicines=med_list_str)
        
        logger.info(f"ConversationAgent analyzing input against {len(valid_medicines)} known medicines...")
        
        # 1. Ask Groq to extract structured data
        llm_response = self.call_llm(
            context=context,
            system_prompt=prompt,
            user_prompt=context.raw_message,
            expect_json=True
        )
        
        print("Groq raw response:", llm_response)
        
        # 2. Parse results
        parsed_data = llm_response.get("content", {})
        print("Parsed result:", parsed_data)
        
        # 3. Update execution context
        context.intent = parsed_data.get("intent", "unknown")
        context.prescription_mentioned = parsed_data.get("prescription_mentioned", False)
        
        confidence = parsed_data.get("confidence", 0.0)
        logger.info(f"Detected intent '{context.intent}' with confidence {confidence}")
        
        # 4. Extract and validate medicines with Fuzzy Fallback
        medicines_list: List[Dict[str, Any]] = parsed_data.get("medicines", [])
        extracted = []
        
        for m in medicines_list:
            raw_name = m.get("name")
            if raw_name:
                validated_name = self._fuzzy_match_medicine(raw_name, valid_medicines)
                
                if validated_name:
                    extracted.append(ExtractedMedicine(
                        name=validated_name,
                        quantity=int(m.get("quantity", 1)),
                        dosage=str(m.get("dosage", ""))
                    ))
                
        context.extracted_medicines = extracted
        print("Detected intent:", context.intent)
        return context
