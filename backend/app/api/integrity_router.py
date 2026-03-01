from fastapi import APIRouter
from ..services.integrity_service import IntegrityService

router = APIRouter(prefix="/system", tags=["System Integrity"])

@router.get("/integrity")
def get_integrity_score():
    return IntegrityService.compute_integrity()