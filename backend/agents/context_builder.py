"""
Agent 3: Context Builder — Assembles the complete context window for reply generation.
Combines: Knowledge Base + Semantic FAQ match + Past reply history + Thread history.
"""
from sqlalchemy.orm import Session
from models.knowledge_base import KnowledgeBase, FAQ
from models.email import Email
from models.email_thread import EmailThread
from models.reply_history import ReplyHistory
from embeddings.embedding_service import semantic_search
from monitoring.logger import get_logger

log = get_logger("context_builder")


def build_context(user_id: int, email_subject: str, email_body: str,
                  thread_id: str, db: Session) -> dict:
    """
    Build the complete context window for reply generation.
    Returns a dict with all context components.
    """
    context = {
        "knowledge_context": "",
        "faq_match": None,
        "thread_history": [],
        "past_reply_style": None,
        "signature": "",
        "tone": "Professional and friendly",
    }

    # ── Knowledge Base ──
    kb = db.query(KnowledgeBase).filter(
        KnowledgeBase.user_id == user_id
    ).first()

    if kb:
        parts = []
        if kb.company_name:
            parts.append(f"Company: {kb.company_name}")
        if kb.tone:
            parts.append(f"Reply tone: {kb.tone}")
            context["tone"] = kb.tone
        if kb.business_description:
            parts.append(f"Business: {kb.business_description}")
        if kb.writing_examples:
            parts.append(f"Writing style examples: {kb.writing_examples}")
        if kb.industry:
            parts.append(f"Industry: {kb.industry}")
        if kb.signature:
            context["signature"] = kb.signature

        context["knowledge_context"] = "\n".join(parts)

    # ── Semantic FAQ Search (replaces keyword matching) ──
    try:
        email_text = f"{email_subject} {email_body[:500]}"
        faq_matches = semantic_search(
            query_text=email_text,
            db=db,
            table="faq_embeddings",
            join_table="faqs",
            top_k=1,
            user_id=user_id,
        )

        if faq_matches and faq_matches[0]["similarity"] > 0.65:
            match = faq_matches[0]
            context["faq_match"] = {
                "question": match["question"],
                "answer": match["answer"],
                "similarity": match["similarity"],
            }
            log.info(f"FAQ semantic match found (sim: {match['similarity']:.3f}): {match['question'][:50]}")
        else:
            log.info("No FAQ semantic match above threshold (0.65)")

    except Exception as e:
        log.warning(f"Semantic FAQ search failed: {e}. Falling back to no FAQ context.")

    # ── Thread History (NEW) ──
    if thread_id:
        try:
            thread_emails = db.query(Email).filter(
                Email.thread_id == thread_id,
                Email.user_id == user_id,
            ).order_by(Email.received_at.desc()).limit(5).all()

            for te in reversed(thread_emails):
                context["thread_history"].append({
                    "sender": te.sender_name or te.sender,
                    "subject": te.subject,
                    "body_preview": (te.body or "")[:300],
                    "draft_reply": (te.draft_reply or "")[:200],
                    "received_at": te.received_at.isoformat() if te.received_at else None,
                })

            # Update thread summary
            thread_record = db.query(EmailThread).filter(
                EmailThread.thread_id == thread_id,
                EmailThread.user_id == user_id,
            ).first()

            if not thread_record:
                thread_record = EmailThread(
                    thread_id=thread_id,
                    user_id=user_id,
                    message_count=len(thread_emails),
                )
                db.add(thread_record)
            else:
                thread_record.message_count = len(thread_emails)

            db.commit()

            log.info(f"Thread context built: {len(thread_emails)} messages in thread {thread_id[:20]}...")

        except Exception as e:
            log.warning(f"Thread history retrieval failed: {e}")

    # ── Past Reply Style (Personalization) ──
    try:
        recent_replies = db.query(ReplyHistory).filter(
            ReplyHistory.user_id == user_id,
        ).order_by(ReplyHistory.created_at.desc()).limit(10).all()

        if recent_replies:
            # Determine preferred style based on most selected
            style_counts = {}
            edit_rate = 0
            for rh in recent_replies:
                if rh.selected_style:
                    style_counts[rh.selected_style] = style_counts.get(rh.selected_style, 0) + 1
                if rh.was_edited:
                    edit_rate += 1

            if style_counts:
                preferred_style = max(style_counts, key=style_counts.get)
                context["past_reply_style"] = {
                    "preferred": preferred_style,
                    "edit_rate": edit_rate / len(recent_replies),
                }
                log.info(f"User prefers '{preferred_style}' replies (edit rate: {edit_rate}/{len(recent_replies)})")

    except Exception as e:
        log.warning(f"Reply history lookup failed: {e}")

    return context


def format_thread_for_prompt(thread_history: list[dict]) -> str:
    """Format thread history into a string for LLM prompt injection."""
    if not thread_history:
        return ""

    lines = ["CONVERSATION THREAD (most recent last):"]
    for msg in thread_history:
        sender = msg.get("sender", "Unknown")
        body = msg.get("body_preview", "")
        reply = msg.get("draft_reply", "")
        lines.append(f"  From: {sender}")
        lines.append(f"  Message: {body}")
        if reply:
            lines.append(f"  Our Reply: {reply}")
        lines.append("  ---")

    return "\n".join(lines)
