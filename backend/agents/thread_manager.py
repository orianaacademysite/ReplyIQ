"""
Thread Manager — Maintains conversation context across email threads.
Retrieves thread history, builds context summaries, and detects intent evolution.
"""
from sqlalchemy.orm import Session
from models.email import Email
from models.email_thread import EmailThread
from monitoring.logger import get_logger

log = get_logger("thread_manager")


def get_thread_context(thread_id: str, user_id: int, db: Session,
                       max_messages: int = 5) -> dict:
    """
    Retrieve thread context for reply generation.
    Returns a dict with thread messages and metadata.
    """
    if not thread_id:
        return {"messages": [], "message_count": 0, "has_previous_replies": False}

    thread_emails = db.query(Email).filter(
        Email.thread_id == thread_id,
        Email.user_id == user_id,
    ).order_by(Email.received_at.desc()).limit(max_messages).all()

    messages = []
    has_previous_replies = False

    for email in reversed(thread_emails):
        msg = {
            "sender": email.sender_name or email.sender,
            "subject": email.subject,
            "body_preview": (email.body or "")[:300],
            "summary": email.ai_summary or "",
            "received_at": email.received_at.isoformat() if email.received_at else None,
        }

        if email.draft_reply and email.draft_status in ("sent", "auto_sent"):
            msg["our_reply"] = email.draft_reply[:200]
            has_previous_replies = True

        messages.append(msg)

    return {
        "messages": messages,
        "message_count": len(thread_emails),
        "has_previous_replies": has_previous_replies,
    }


def update_thread_summary(thread_id: str, user_id: int,
                          summary: str, db: Session):
    """Update or create thread context summary."""
    thread = db.query(EmailThread).filter(
        EmailThread.thread_id == thread_id,
        EmailThread.user_id == user_id,
    ).first()

    email_count = db.query(Email).filter(
        Email.thread_id == thread_id,
        Email.user_id == user_id,
    ).count()

    if thread:
        thread.last_context_summary = summary
        thread.message_count = email_count
    else:
        thread = EmailThread(
            thread_id=thread_id,
            user_id=user_id,
            last_context_summary=summary,
            message_count=email_count,
        )
        db.add(thread)

    db.commit()
    log.info(f"Thread summary updated: {thread_id[:20]}... ({email_count} messages)")


def detect_intent_evolution(thread_messages: list[dict]) -> str:
    """
    Analyze how user intent has evolved across the thread.
    Returns a brief description for the AI prompt.
    """
    if len(thread_messages) <= 1:
        return "new_conversation"

    # Simple heuristic: check if the latest message introduces new topics
    first_subject = thread_messages[0].get("subject", "")
    latest_body = thread_messages[-1].get("body_preview", "")

    has_follow_up_cues = any(
        cue in latest_body.lower()
        for cue in ["also", "another question", "additionally", "by the way",
                     "one more", "follow up", "following up", "update"]
    )

    if has_follow_up_cues:
        return "follow_up_with_new_topics"

    has_escalation = any(
        cue in latest_body.lower()
        for cue in ["urgent", "asap", "still waiting", "no response",
                     "disappointed", "escalate", "manager"]
    )

    if has_escalation:
        return "escalation"

    return "continuing_discussion"
