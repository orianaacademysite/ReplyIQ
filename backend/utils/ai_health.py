"""
AI Health Check utility — probes Gemini availability per user.
Caches results in the `users` table to avoid repeated probes.
"""
import google.generativeai as genai
from datetime import datetime, timezone, timedelta
from sqlalchemy.orm import Session
from config.models import GEMINI_MODEL
from monitoring.logger import get_logger

log = get_logger("ai_health")

# Probe cache durations (avoid hammering the API)
_FRESH_IF_AVAILABLE = timedelta(minutes=10)   # If available, don't re-check for 10 min
_FRESH_IF_UNAVAILABLE = timedelta(minutes=2)  # If unavailable, re-check after 2 min


async def check_gemini_availability(user_id: int, db: Session) -> bool:
    """
    Check if Gemini is available for a user. Returns True/False.
    Uses cached result if fresh enough; otherwise probes the API.
    """
    from models.user import User

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        log.warning(f"User {user_id} not found during Gemini availability check")
        return False

    gemini_key = user.get_gemini_key()
    if not gemini_key:
        log.info(f"[AIHealth] User {user_id}: No Gemini key configured")
        return False

    # Check cache freshness
    now = datetime.now(timezone.utc)
    if user.gemini_checked_at:
        age = now - user.gemini_checked_at
        cache_ttl = _FRESH_IF_AVAILABLE if user.gemini_available else _FRESH_IF_UNAVAILABLE
        if age < cache_ttl:
            log.info(
                f"[AIHealth] User {user_id}: Cached result={user.gemini_available} "
                f"(age={age.total_seconds():.0f}s, ttl={cache_ttl.total_seconds():.0f}s)"
            )
            return user.gemini_available

    # Probe Gemini with a minimal 1-token request
    available = False
    try:
        # Import to avoid top-level async issues if needed, but we already have genai
        genai.configure(api_key=gemini_key)
        model = genai.GenerativeModel(
            model_name=GEMINI_MODEL,
            generation_config=genai.GenerationConfig(max_output_tokens=1),
        )
        # Use the async version of generate_content to avoid blocking the event loop
        response = await model.generate_content_async("Hi")
        # If we got a response without raising, Gemini is live
        available = True
        log.info(f"[AIHealth] User {user_id}: Gemini probe SUCCESS")
    except Exception as e:
        error_str = str(e).lower()
        if "429" in error_str or "quota" in error_str or "resource_exhausted" in error_str:
            log.warning(f"[AIHealth] User {user_id}: Gemini QUOTA EXHAUSTED: {e}")
        else:
            log.warning(f"[AIHealth] User {user_id}: Gemini probe FAILED: {e}")
        available = False

    # Update cache
    user.gemini_available = available
    user.gemini_checked_at = now
    if available:
        user.gemini_quota_exceeded = False  # Clear quota flag on successful probe
    else:
        user.gemini_quota_exceeded = True
    
    # We are in an async def, but db is a sync Session. 
    # This commit is synchronous and blocking, but much faster than a network call.
    db.commit()

    return available
