"""
Rate Limiter + Budget Guard — Per-user daily API usage control.
Checks budget BEFORE making LLM calls. Records usage after calls.
"""
from datetime import date
from sqlalchemy.orm import Session
from models.api_usage import APIUsage
from models.user import User
from monitoring.logger import get_logger

log = get_logger("rate_limiter")


def check_budget(user_id: int, service: str, db: Session) -> bool:
    """
    Check if user is within their daily API quota.
    Returns True if the call is allowed, False if budget is exhausted.
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return False

    today = date.today()
    limit = user.daily_gemini_limit if service == "gemini" else user.daily_hf_limit

    usage = db.query(APIUsage).filter(
        APIUsage.user_id == user_id,
        APIUsage.service == service,
        APIUsage.date == today,
    ).first()

    if not usage:
        return True  # No usage today

    if usage.call_count >= limit:
        log.warning(f"Budget exhausted for user {user_id}, service={service} "
                    f"({usage.call_count}/{limit} calls today)")
        return False

    return True


def record_usage(user_id: int, service: str, tokens: int, db: Session):
    """Record an API call in the usage tracking table."""
    today = date.today()

    usage = db.query(APIUsage).filter(
        APIUsage.user_id == user_id,
        APIUsage.service == service,
        APIUsage.date == today,
    ).first()

    if usage:
        usage.call_count += 1
        usage.tokens_used += tokens
    else:
        usage = APIUsage(
            user_id=user_id,
            service=service,
            tokens_used=tokens,
            call_count=1,
            date=today,
        )
        db.add(usage)

    db.commit()
    log.info(f"Usage recorded: user={user_id}, service={service}, "
             f"calls={usage.call_count}, tokens={usage.tokens_used}")


def get_usage_summary(user_id: int, db: Session) -> dict:
    """Get today's usage summary for a user."""
    today = date.today()
    user = db.query(User).filter(User.id == user_id).first()

    summary = {}
    for service in ["gemini", "huggingface"]:
        usage = db.query(APIUsage).filter(
            APIUsage.user_id == user_id,
            APIUsage.service == service,
            APIUsage.date == today,
        ).first()

        limit = user.daily_gemini_limit if service == "gemini" else user.daily_hf_limit

        summary[service] = {
            "calls_today": usage.call_count if usage else 0,
            "tokens_today": usage.tokens_used if usage else 0,
            "daily_limit": limit,
            "remaining": limit - (usage.call_count if usage else 0),
        }

    return summary
