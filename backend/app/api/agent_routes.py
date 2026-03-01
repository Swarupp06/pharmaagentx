from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from backend.app.agent.multi_agent.orchestrator import run_multi_agent
from backend.app.core.security import get_current_user
from backend.app.core.database import SessionLocal
from backend.app.models.patient import Patient
from backend.app.services.ocr_service import extract_text_from_prescription
import json

router = APIRouter()


# =====================================================
# 🧠 TEXT CHAT ENDPOINT
# =====================================================

@router.post("/agent/chat")
async def agent_chat(message: str, user=Depends(get_current_user)):
    db = SessionLocal()

    try:
        # Get patient linked to logged-in user
        patient = db.query(Patient).filter(
            Patient.user_id == user.id
        ).first()

        if not patient:
            raise HTTPException(
                status_code=404,
                detail="Patient profile not found for this user."
            )

        # Inject patient ID context automatically
        full_prompt = (
            f"Patient ID: {patient.id}. "
            f"User says: {message}"
        )

        # 🔥 IMPORTANT: Await async multi-agent
        output = await run_multi_agent(
            message=full_prompt,
            patient_id=patient.id
        )

        # Clean structured JSON if returned
        try:
            parsed = json.loads(output)
            if isinstance(parsed, dict) and "action_input" in parsed:
                return {"response": parsed["action_input"]}
        except Exception:
            pass

        return {"response": output}

    finally:
        db.close()


# =====================================================
# 📸 FREE OCR PRESCRIPTION UPLOAD ENDPOINT
# =====================================================

@router.post("/agent/upload-prescription")
async def upload_prescription(
    file: UploadFile = File(...),
    user=Depends(get_current_user)
):
    db = SessionLocal()

    try:
        # Get patient
        patient = db.query(Patient).filter(
            Patient.user_id == user.id
        ).first()

        if not patient:
            raise HTTPException(
                status_code=404,
                detail="Patient not found."
            )

        # Read uploaded image
        image_bytes = await file.read()

        # Extract text using FREE Tesseract OCR
        extracted_text = extract_text_from_prescription(image_bytes)

        # 🔥 Await multi-agent here as well
        response = await run_multi_agent(
            message=f"Patient ID: {patient.id}. Prescription text: {extracted_text}",
            patient_id=patient.id
        )

        return {
            "extracted_text": extracted_text,
            "agent_response": response
        }

    finally:
        db.close()