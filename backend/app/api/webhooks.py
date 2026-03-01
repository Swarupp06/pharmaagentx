from fastapi import APIRouter, Request

router = APIRouter()

@router.post("/warehouse")
async def warehouse_webhook(payload: dict):
    print("📦 Warehouse fulfillment triggered:")
    print(payload)
    return {"status": "received"}