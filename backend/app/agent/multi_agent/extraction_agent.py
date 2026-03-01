import json
import httpx

OLLAMA_URL = "http://localhost:11434/api/chat"
OLLAMA_MODEL = "mistral:latest"  # make sure this model exists in ollama


EXTRACTION_SYSTEM_PROMPT = """
You are a pharmaceutical information extraction agent.

Extract structured medicine order details from messy human conversation.

You must respond with RAW JSON ONLY.
No markdown.
No explanation.
No backticks.

Return ONLY valid JSON in this format:

{
  "medicine_name": "",
  "quantity": 0,
  "unit": "",
  "dosage": "",
  "clarification_needed": false,
  "clarification_question": ""
}

Rules:
- If medicine is unclear → clarification_needed = true
- If user says "same as last time" → clarification_needed = true
- If quantity missing → assume 1 but set clarification_needed = true
- Do NOT hallucinate medicine names
"""


async def run_extraction(user_message: str):

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                OLLAMA_URL,
                json={
                    "model": OLLAMA_MODEL,
                    "messages": [
                        {"role": "system", "content": EXTRACTION_SYSTEM_PROMPT},
                        {"role": "user", "content": user_message}
                    ],
                    "stream": False,
                    "options": {
                        "temperature": 0.2
                    }
                }
            )

        result = response.json()

        # 🔥 DEBUG PRINT (temporary)
        print("🔍 OLLAMA RAW RESPONSE:", result)

        # ✅ Safe parsing
        if "message" in result and "content" in result["message"]:
            content = result["message"]["content"]
        else:
            print("⚠️ Unexpected Ollama response format")
            return {
                "medicine_name": "",
                "quantity": 0,
                "unit": "",
                "dosage": "",
                "clarification_needed": True,
                "clarification_question": "Extraction failed. Please rephrase your request."
            }

        # Remove accidental markdown formatting
        content = content.strip()
        if content.startswith("```"):
            content = content.strip("`").strip()

        return json.loads(content)

    except Exception as e:
        print("❌ Extraction Error:", str(e))
        return {
            "medicine_name": "",
            "quantity": 0,
            "unit": "",
            "dosage": "",
            "clarification_needed": True,
            "clarification_question": "I couldn't understand the medicine details. Could you clarify?"
        }