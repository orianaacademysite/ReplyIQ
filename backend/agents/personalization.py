"""
Personalization Agent — Cold-start handling and learned user preferences.
"""
from sqlalchemy.orm import Session
from models.user import User
from models.knowledge_base import KnowledgeBase
from models.reply_history import ReplyHistory
from monitoring.logger import get_logger

log = get_logger("personalization")

# ── Default Tone Presets ──
TONE_PRESETS = {
    "professional": "Professional and formal. Use clear, concise language.",
    "friendly": "Warm and approachable. Use casual but polite language.",
    "concise": "Extremely brief and to the point. No filler.",
    "technical": "Technical and precise. Use domain-specific terminology.",
}

# ── Industry Presets (cold-start defaults) ──
INDUSTRY_PRESETS = {
    "tech": {
        "tone": "professional",
        "typical_categories": ["Client Request", "Support Email", "Partnership Request"],
        "response_style": "Direct, solution-oriented, reference technical docs when relevant.",
    },
    "healthcare": {
        "tone": "professional",
        "typical_categories": ["Client Request", "Support Email"],
        "response_style": "Empathetic, clear, avoid medical advice. Reference established policies.",
    },
    "ecommerce": {
        "tone": "friendly",
        "typical_categories": ["Support Email", "Client Request"],
        "response_style": "Helpful, focus on order status and resolution. Be apologetic for issues.",
    },
    "education": {
        "tone": "friendly",
        "typical_categories": ["Client Request", "Other"],
        "response_style": "Encouraging, informative, provide clear next steps.",
    },
    "finance": {
        "tone": "professional",
        "typical_categories": ["Client Request", "Partnership Request"],
        "response_style": "Formal, precise, cite specific numbers. Never speculate.",
    },
    "default": {
        "tone": "professional",
        "typical_categories": ["Other"],
        "response_style": "Professional and helpful. Be direct and clear.",
    },
}


def get_user_profile(user_id: int, db: Session) -> dict:
    """
    Build a full personalization profile for the user.
    Handles cold-start (no history) with smart defaults.
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return _cold_start_profile("default")

    kb = db.query(KnowledgeBase).filter(KnowledgeBase.user_id == user_id).first()

    # Check if user has enough history for personalization
    reply_count = db.query(ReplyHistory).filter(
        ReplyHistory.user_id == user_id
    ).count()

    is_cold_start = reply_count < 5

    if is_cold_start:
        log.info(f"Cold start for user {user_id} ({reply_count} replies). Using presets.")
        industry = (user.industry or (kb.industry if kb else None) or "default").lower()
        profile = _cold_start_profile(industry)

        # Override with any user-provided settings
        if user.default_tone_preset:
            profile["tone_preset"] = user.default_tone_preset
            profile["tone_description"] = TONE_PRESETS.get(
                user.default_tone_preset, TONE_PRESETS["professional"]
            )
        if kb and kb.tone:
            profile["tone_description"] = kb.tone

        return profile

    # ── Warm Start: Learn from history ──
    log.info(f"Warm start for user {user_id} ({reply_count} replies). Learning preferences.")

    recent_replies = db.query(ReplyHistory).filter(
        ReplyHistory.user_id == user_id
    ).order_by(ReplyHistory.created_at.desc()).limit(20).all()

    # Determine preferred style
    style_counts = {}
    edit_count = 0
    for rh in recent_replies:
        if rh.selected_style:
            style_counts[rh.selected_style] = style_counts.get(rh.selected_style, 0) + 1
        if rh.was_edited:
            edit_count += 1

    preferred_style = max(style_counts, key=style_counts.get) if style_counts else "friendly"
    edit_rate = edit_count / len(recent_replies) if recent_replies else 0

    tone_desc = TONE_PRESETS.get(user.default_tone_preset, "Professional and friendly")
    if kb and kb.tone:
        tone_desc = kb.tone

    return {
        "is_cold_start": False,
        "tone_preset": user.default_tone_preset or "professional",
        "tone_description": tone_desc,
        "preferred_style": preferred_style,
        "edit_rate": round(edit_rate, 2),
        "reply_count": reply_count,
        "industry": user.industry or "default",
        "writing_examples": kb.writing_examples if kb else "",
    }


def _cold_start_profile(industry: str) -> dict:
    """Generate a default profile for new users."""
    preset = INDUSTRY_PRESETS.get(industry, INDUSTRY_PRESETS["default"])
    return {
        "is_cold_start": True,
        "tone_preset": preset["tone"],
        "tone_description": TONE_PRESETS[preset["tone"]],
        "preferred_style": "friendly",
        "edit_rate": 0.0,
        "reply_count": 0,
        "industry": industry,
        "response_style": preset["response_style"],
        "writing_examples": "",
    }
