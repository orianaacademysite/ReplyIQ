from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from database.connection import get_db
from models.user import User
from models.email import Email
from models.email_account import EmailAccount
from models.knowledge_base import KnowledgeBase, FAQ
from auth.security import get_current_user
from ai_services.gemini_service import generate_reply, build_knowledge_context
from ai_services.huggingface_service import process_email_lightweight
from email_services.gmail_service import send_gmail_reply, mark_gmail_as_read
from email_services.zoho_service import send_zoho_reply
from models.reply_history import ReplyHistory
import asyncio
from datetime import datetime

router = APIRouter(prefix="/api/emails", tags=["Emails"])


@router.get("")
def get_emails(
    category: Optional[str] = Query(None),
    priority: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    from datetime import datetime, timedelta
    five_days_ago = datetime.utcnow() - timedelta(days=5)
    query = db.query(Email).filter(
        Email.user_id == current_user.id,
        Email.received_at >= five_days_ago
    )

    # Support multiple categories with OR logic (comma-separated)
    if category and category != "All":
        cats = [c.strip() for c in category.split(",") if c.strip()]
        if cats:
            from sqlalchemy import or_
            conditions = []
            for cat in cats:
                if cat == "Replied":
                    conditions.append(Email.draft_status.in_(["sent", "auto_sent"]))
                elif cat == "Manual Reply Required":
                    conditions.append(Email.ai_category == "Manual Reply Required")
                else:
                    conditions.append(Email.ai_category == cat)
            query = query.filter(or_(*conditions))

    if priority:
        query = query.filter(Email.ai_priority == priority)

    if status:
        query = query.filter(Email.draft_status == status)

    if search:
        query = query.filter(
            (Email.subject.ilike(f"%{search}%")) | (Email.sender.ilike(f"%{search}%"))
        )

    emails = query.order_by(Email.received_at.desc()).all()
    return [e.to_dict() for e in emails]


@router.get("/stats")
def get_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    from datetime import datetime, timedelta
    five_days_ago = datetime.utcnow() - timedelta(days=5)

    base_query = db.query(Email).filter(
        Email.user_id == current_user.id,
        Email.received_at >= five_days_ago
    )

    total = base_query.count()
    unread = base_query.filter(Email.is_read == False).count()
    drafts = base_query.filter(Email.draft_status == "generated").count()
    high_priority = base_query.filter(Email.ai_priority == "High").count()
    medium_priority = base_query.filter(Email.ai_priority == "Medium").count()
    low_priority = base_query.filter(Email.ai_priority == "Low").count()

    # Replied = manual sent
    replied = base_query.filter(Email.draft_status == "sent").count()

    # Auto Replied = automated sent
    auto_replied = base_query.filter(Email.draft_status == "auto_sent").count()

    # Manual Reply Required = large emails flagged by the monitor
    manual_reply = base_query.filter(Email.ai_category == "Manual Reply Required").count()

    # Category breakdown
    categories = {}
    for cat in [
        "Client Request", "Support Email", "Partnership Request",
        "Promotion", "Newsletter", "Notification",
        "Manual Reply Required", "Other"
    ]:
        count = db.query(Email).filter(
            Email.user_id == current_user.id, Email.ai_category == cat
        ).count()
        if count > 0:
            categories[cat] = count

    return {
        "total": total,
        "unread": unread,
        "drafts_ready": drafts,
        "high_priority": high_priority,
        "medium_priority": medium_priority,
        "low_priority": low_priority,
        "replied": replied,
        "auto_replied": auto_replied,
        "manual_reply": manual_reply,
        "categories": categories,
    }


@router.post("/refresh")
async def refresh_emails(current_user: User = Depends(get_current_user)):
    """Manually trigger a scan for new emails for the current user."""
    from email_services.email_monitor import check_new_emails
    await check_new_emails(user_id=current_user.id)
    return {"message": "Inbox refreshed successfully"}


@router.get("/{email_id}")
def get_email_detail(
    email_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    email = db.query(Email).filter(
        Email.id == email_id, Email.user_id == current_user.id
    ).first()
    if not email:
        raise HTTPException(status_code=404, detail="Email not found")

    # Mark as read when user opens email detail
    email.is_read = True
    db.commit()
    return email.to_dict()


class RegenerateRequest(BaseModel):
    tone: Optional[str] = None


@router.post("/{email_id}/regenerate")
async def regenerate_reply(
    email_id: int,
    req: RegenerateRequest = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    email = db.query(Email).filter(
        Email.id == email_id, Email.user_id == current_user.id
    ).first()
    if not email:
        raise HTTPException(status_code=404, detail="Email not found")

    kb = db.query(KnowledgeBase).filter(KnowledgeBase.user_id == current_user.id).first()
    faqs = db.query(FAQ).filter(FAQ.user_id == current_user.id).all()
    kb_context = build_knowledge_context(kb, faqs)
    signature = kb.signature if kb and kb.signature else ""

    # Use user's personal keys if set
    gemini_key = current_user.get_gemini_key()
    hf_key = current_user.get_huggingface_key()
    current_date = datetime.now().strftime("%Y-%m-%d")

    # Pass HF summary so Gemini doesn't re-process the full body
    replies = await generate_reply(
        email.subject or "",
        email.body or "",
        email.sender_name or "the sender",
        knowledge_context=kb_context,
        signature=signature,
        current_date=current_date, # Add missing current_date
        ai_summary=email.ai_summary or "",
        gemini_api_key=gemini_key,
        hf_api_key=hf_key,
        user_id=current_user.id # Add user_id for quota tracking
    )

    email.draft_reply = replies.get("friendly_reply", "")
    email.draft_status = "generated"
    email.ai_service = replies.get("ai_service", "gemini") # Update service label
    db.commit()

    return {
        "short_reply": replies.get("short_reply", ""),
        "friendly_reply": replies.get("friendly_reply", ""),
        "detailed_reply": replies.get("detailed_reply", ""),
    }


class SendReplyRequest(BaseModel):
    reply_text: str


@router.post("/{email_id}/send")
async def send_reply(
    email_id: int,
    req: SendReplyRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    email = db.query(Email).filter(
        Email.id == email_id, Email.user_id == current_user.id
    ).first()
    if not email:
        raise HTTPException(status_code=404, detail="Email not found")

    account = db.query(EmailAccount).filter(EmailAccount.id == email.account_id).first()
    if not account:
        raise HTTPException(status_code=400, detail="No email account linked")

    success = False
    if account.provider == "gmail":
        success = send_gmail_reply(
            account,
            email.sender,
            email.subject,
            req.reply_text,
            thread_id=email.thread_id,
            original_message_id=email.rfc_message_id or email.message_id,   # Use RFC ID for threading
        )

        # Fix: Mark entire thread as read in Gmail after reply is sent
        if success and email.thread_id:
            mark_gmail_as_read(account, email.thread_id)

    elif account.provider == "zoho":
        success = await send_zoho_reply(
            account, email.sender, email.subject, req.reply_text, email.thread_id
        )

    if not success:
        raise HTTPException(status_code=500, detail="Failed to send reply")

    # Update local record: mark sent + read + move to Replied category
    email.draft_reply = req.reply_text
    email.draft_status = "sent"
    email.is_read = True
    email.ai_category = "Replied"   # Fix: Ensure it shows under "Replied" category in UI

    # Track reply in history for personalization learning
    history = ReplyHistory(
        email_id=email.id,
        user_id=current_user.id,
        selected_style="custom",
        original_draft=email.draft_reply,
        final_text=req.reply_text,
        was_edited=(email.draft_reply != req.reply_text),
    )
    db.add(history)
    db.commit()

    return {"message": "Reply sent successfully"}


class UpdateDraftRequest(BaseModel):
    draft_reply: str


@router.put("/{email_id}/draft")
def update_draft(
    email_id: int,
    req: UpdateDraftRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    email = db.query(Email).filter(
        Email.id == email_id, Email.user_id == current_user.id
    ).first()
    if not email:
        raise HTTPException(status_code=404, detail="Email not found")

    email.draft_reply = req.draft_reply
    email.draft_status = "edited"

    # Track edit in history for personalization learning
    history = ReplyHistory(
        email_id=email.id,
        user_id=current_user.id,
        selected_style="edited",
        original_draft=email.draft_reply,
        final_text=req.draft_reply,
        was_edited=True,
    )
    db.add(history)
    db.commit()

    return {"message": "Draft updated"}


@router.post("/sync")
async def sync_inbox(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Force sync the user's inbox by polling all connected email accounts.
    Returns count of new emails found and timestamp.
    """
    from email_services.email_monitor import check_new_emails

    # Count emails before sync
    before_count = db.query(Email).filter(Email.user_id == current_user.id).count()

    # Run the sync
    await check_new_emails(user_id=current_user.id)

    # Count emails after sync
    after_count = db.query(Email).filter(Email.user_id == current_user.id).count()
    new_emails_found = max(0, after_count - before_count)

    return {
        "new_emails_found": new_emails_found,
        "synced_at": datetime.utcnow().isoformat(),
        "total_emails": after_count,
    }


@router.post("/refresh")
async def refresh_emails(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Legacy alias for sync_inbox — keeps frontend refreshEmails() working.
    """
    return await sync_inbox(current_user=current_user, db=db)

