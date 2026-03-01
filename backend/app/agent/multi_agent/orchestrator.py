from .ordering_agent import get_ordering_agent
from .safety_agent import run_safety_check
from .refill_agent import run_refill_check
from .procurement_agent import run_procurement
from .extraction_agent import run_extraction


async def run_multi_agent(message, patient_id=None):

    # =====================================================
    # 🔹 STEP 1: Extraction Agent (LLM Parsing Layer)
    # =====================================================
    extracted = await run_extraction(message)

    if not isinstance(extracted, dict):
        return "Extraction failed. Please try again."

    # Handle clarification scenario
    if extracted.get("clarification_needed"):
        return extracted.get("clarification_question")

    # =====================================================
    # 🔹 STEP 2: Normalize Extracted Data
    # =====================================================
    medicine_name = extracted.get("medicine_name", "").strip()
    quantity = extracted.get("quantity", 0)
    unit = extracted.get("unit", "").lower().strip()

    # Normalize plural units (strips -> strip, tablets -> tablet)
    if unit.endswith("s"):
        unit = unit[:-1]

    # Basic validation
    if not medicine_name or quantity <= 0:
        return "Invalid medicine details. Please clarify your request."

    # =====================================================
    # 🔹 STEP 3: Safety Agent
    # =====================================================
    is_safe, safety_msg = run_safety_check(medicine_name, quantity)

    if not is_safe:
        return f"Safety Agent Blocked: {safety_msg}"

    # =====================================================
    # 🔹 STEP 4: Ordering Agent (Tool Execution Layer)
    # =====================================================
    ordering_agent = get_ordering_agent()

    structured_message = f"""
    Patient ID: {patient_id}
    Medicine: {medicine_name}
    Quantity: {quantity}
    Unit: {unit}
    """

    order_response = ordering_agent.run(structured_message)

    # =====================================================
    # 🔹 STEP 5: Refill Intelligence (Non-blocking)
    # =====================================================
    if patient_id:
        try:
            run_refill_check(patient_id)
        except Exception as e:
            print("⚠️ Refill check error:", str(e))

    return order_response