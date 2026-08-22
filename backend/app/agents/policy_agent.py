"""
Pharma Agent - Policy Agent
"""
from app.agents.base_agent import BaseAgent, AgentContext
from app.models.medicine import Medicine
from app.models.medical_record import MedicalRecord


class PolicyAgent(BaseAgent):
    """
    Enforces safety and pharmacy policy rules:
      - Validates formulary presence.
      - Checks prescription requirements.
      - Checks allergy conflicts.
    """
    def __init__(self, db):
        super().__init__(name="policy_agent", db=db)
        
    def execute(self, context: AgentContext) -> AgentContext:
        # If not an order/refill, skip checking
        if context.intent not in ["order", "refill"]:
            return context

        reasons = []
        allergy_conflict = False
        
        # Load patient medical record for allergies
        medical_record = self.db.query(MedicalRecord).filter(
            MedicalRecord.user_id == context.user_id
        ).first()
        
        # Extract known allergens text
        patient_allergies = []
        if medical_record and medical_record.allergy_text:
            patient_allergies = [a.strip().lower() for a in medical_record.allergy_text.split(",")]

        # Validate each requested medicine
        for med in context.extracted_medicines:
            med_name = med.name.lower()
            
            # DB lookup
            db_med = self.db.query(Medicine).filter(
                Medicine.name.ilike(f"%{med_name}%")
            ).first()

            if not db_med:
                reasons.append(f"Medicine '{med.name}' not found in our formulary.")
                continue

            # Check Prescription requirement
            if db_med.prescription_required and not context.prescription_mentioned:
                # Also check if it's already verified in their medical record
                if not medical_record or not medical_record.prescription_image_path:
                    reasons.append(f"'{db_med.name}' requires a valid prescription on file.")

            # Check Allergies
            if patient_allergies and db_med.description:
                desc = str(db_med.description).lower()
                for allergen in patient_allergies:
                    if allergen in desc or allergen in db_med.name.lower():
                        allergy_conflict = True
                        reasons.append(
                            f"⚠️ CRITICAL: '{db_med.name}' conflicts with your known allergy to '{allergen}'."
                        )

        approved = len(reasons) == 0
        
        # Update context
        context.policy_approved = approved
        context.policy_reasons = reasons
        context.allergy_conflict = allergy_conflict
        
        return context
