from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database.connection import get_db
from models.user import User
from auth.security import get_current_user
from config.models import GEMINI_MODEL, HF_MODEL, EMBEDDING_MODEL, GEMINI_DISPLAY_NAME, HF_DISPLAY_NAME

router = APIRouter()


@router.get("/status")
async def get_system_status():
    """Return the current availability status of AI services."""
    return {
        "gemini": {
            "available": True,
            "model": GEMINI_MODEL,
            "display_name": GEMINI_DISPLAY_NAME,
            "message": "Gemini service is online. Quota depends on your valid API key."
        },
        "huggingface": {
            "available": True,
            "model": HF_MODEL,
            "display_name": HF_DISPLAY_NAME,
            "message": "Hugging Face service is online. Quota depends on your valid API key."
        },
        "fallback_active": False,
        "template_only": False,
    }


@router.get("/ai/status")
async def get_ai_status(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Return per-user AI provider status with live availability + model info.
    Called by Settings page and optionally by the frontend status indicator.
    """
    from utils.ai_health import check_gemini_availability

    # Run the cached probe (returns from cache if fresh)
    gemini_available = await check_gemini_availability(current_user.id, db)

    # Refresh user to get latest flags
    db.refresh(current_user)

    return {
        "gemini": {
            "available": gemini_available,
            "model": GEMINI_MODEL,
            "display_name": GEMINI_DISPLAY_NAME,
            "has_key": bool(current_user.gemini_api_key_enc),
            "quota_exceeded": current_user.gemini_quota_exceeded,
            "checked_at": current_user.gemini_checked_at.isoformat() if current_user.gemini_checked_at else None,
        },
        "huggingface": {
            "available": True,  # HF doesn't have a strict daily limit for inference
            "model": HF_MODEL,
            "display_name": HF_DISPLAY_NAME,
            "has_key": bool(current_user.huggingface_api_key_enc),
        },
        "fallback_active": not gemini_available and bool(current_user.huggingface_api_key_enc),
        "template_only": not gemini_available and not bool(current_user.huggingface_api_key_enc),
    }
