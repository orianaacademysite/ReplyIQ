from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from database.connection import get_db
from models.user import User
from auth.security import get_current_user

router = APIRouter(prefix="/api/users", tags=["Users"])

class AIKeysUpdate(BaseModel):
    gemini_api_key: Optional[str] = None
    huggingface_api_key: Optional[str] = None

@router.get("/me/ai-keys")
def get_ai_keys_status(current_user: User = Depends(get_current_user)):
    """Return status of AI keys (masked for security)."""
    return {
        "has_gemini_key": bool(current_user.gemini_api_key_enc),
        "has_huggingface_key": bool(current_user.huggingface_api_key_enc),
        "gemini_quota_exceeded": current_user.gemini_quota_exceeded,
        "gemini_key_updated_at": current_user.gemini_key_updated_at.isoformat() if current_user.gemini_key_updated_at else None,
        "hf_key_updated_at": current_user.hf_key_updated_at.isoformat() if current_user.hf_key_updated_at else None,
    }

@router.put("/me/ai-keys")
async def update_ai_keys(
    req: AIKeysUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Securely update personal AI API keys."""
    if req.gemini_api_key is not None:
        current_user.set_gemini_key(req.gemini_api_key)
        current_user.gemini_quota_exceeded = False # Reset on new key
    
    if req.huggingface_api_key is not None:
        current_user.set_huggingface_key(req.huggingface_api_key)
    
    db.commit()

    # Immediately probe Gemini availability with the new key
    if req.gemini_api_key is not None:
        try:
            from utils.ai_health import check_gemini_availability
            available = await check_gemini_availability(current_user.id, db)
            print(f"[UserRoutes] Gemini probe after key update: available={available}", flush=True)
        except Exception as e:
            print(f"[UserRoutes] Gemini probe failed: {e}", flush=True)

    return {"message": "AI keys updated successfully"}
