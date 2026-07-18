"""
AI Router — Central intelligence layer that orchestrates the multi-agent pipeline.
Determines the processing path for each email based on multiple factors.

PATH A: FAQ auto-reply (high-confidence semantic match → skip LLM)
PATH B: Summarize → Context Build → Reply Generate → Validate
PATH C: Summary only (newsletters, promotions, notifications)
"""
import time
from datetime import datetime, timezone
from sqlalchemy.orm import Session

from agents.classifier import classify_and_prioritize
from agents.summarizer import summarize_email
from agents.context_builder import build_context
from agents.reply_generator import generate_reply
from agents.validator import validate_reply
from agents.personalization import get_user_profile
from utils.rate_limiter import check_budget, record_usage
from models.email import Email
from models.email_account import EmailAccount
from models.user import User
from models.auto_reply_rule import AutoReplyRule
from email_services.gmail_service import send_gmail_reply, mark_gmail_as_read
from email_services.zoho_service import send_zoho_reply
from monitoring.logger import get_logger
from monitoring.metrics import (
    emails_processed_total, email_processing_latency_seconds, errors_total
)

log = get_logger("ai_router")

# Categories that don't need draft generation
SKIP_DRAFT_CATEGORIES = ["Newsletter", "Promotion", "Notification", "Manual Reply Required"]

# Large emails skip Gemini to save quota
LARGE_EMAIL_THRESHOLD = 4000

# Generic email domains — low priority for business emails
GENERIC_DOMAINS = ["gmail.com", "yahoo.com", "outlook.com", "hotmail.com", "icloud.com", "aol.com"]


async def route_email(user_id: int, account_id: int,
                      provider_email_id: str, db: Session) -> dict:
    """
    Main entry point: route an email through the multi-agent pipeline.
    Called by Celery task or direct invocation.
    """
    start_time = time.time()
    result = {"path": "unknown", "email_id": None}

    try:
        # ── Fetch Account & User ──
        account = db.query(EmailAccount).filter(
            EmailAccount.id == account_id
        ).first()
        user = db.query(User).filter(User.id == user_id).first()

        if not account or not user:
            log.error(f"Account or user not found: account={account_id}, user={user_id}")
            return {"path": "error", "reason": "account_or_user_not_found"}

        gemini_key = user.get_gemini_key()
        hf_key = user.get_huggingface_key()

        # ── Fetch Email from provider ──
        # (Email should already be in DB if called from webhook/monitor)
        email_record = db.query(Email).filter(
            Email.message_id == provider_email_id,
            Email.user_id == user_id,
        ).first()

        if not email_record:
            log.warning(f"Email not found in DB: {provider_email_id}")
            return {"path": "error", "reason": "email_not_in_db"}

        result["email_id"] = email_record.id

        subject = email_record.subject or ""
        body = email_record.body or ""
        sender_name = email_record.sender_name or "the sender"

        # ── Agent 1: Classification ──
        classification = classify_and_prioritize(subject, body)
        email_record.ai_category = classification["category"]
        email_record.ai_priority = classification["priority"]

        # Sender domain boost
        sender_email = ""
        sender = email_record.sender or ""
        if "<" in sender:
            sender_email = sender.split("<")[1].split(">")[0].strip()
        else:
            sender_email = sender.strip()
        sender_domain = sender_email.split("@")[1].lower() if "@" in sender_email else ""

        if sender_domain and sender_domain not in GENERIC_DOMAINS:
            email_record.ai_priority = "High"

        # Skip own sent emails
        if sender_email.lower() == (account.email_address or "").lower():
            log.info(f"Skipping own sent email: {provider_email_id}")
            return {"path": "skipped", "reason": "own_email"}

        # No-reply detection
        is_no_reply = "no-reply" in sender_email.lower() or "noreply" in sender_email.lower()
        if is_no_reply:
            email_record.ai_category = "Notification"

        # Large email guard
        is_large = len(body) > LARGE_EMAIL_THRESHOLD
        if is_large:
            email_record.ai_category = "Manual Reply Required"

        # ── Agent 2: Summarization ──
        summary = await summarize_email(subject, body, gemini_key, hf_key)
        email_record.ai_summary = summary

        # ── Determine Processing Path ──
        if email_record.ai_category in SKIP_DRAFT_CATEGORIES:
            # PATH C: Summary only
            email_record.ai_service = "classifier"
            email_record.draft_status = "none"
            db.commit()

            latency = time.time() - start_time
            emails_processed_total.labels(user_id=str(user_id), path="summary_only").inc()
            email_processing_latency_seconds.labels(path="summary_only").observe(latency)
            result["path"] = "summary_only"
            log.info(f"PATH C (summary only) for email {email_record.id}: {classification['category']}")
            return result

        # ── Budget Check ──
        gemini_allowed = check_budget(user_id, "gemini", db) if gemini_key else False
        hf_allowed = check_budget(user_id, "huggingface", db) if hf_key else False

        # ── Agent 3: Context Builder ──
        context = build_context(user_id, subject, body, email_record.thread_id, db)

        # Inject user profile for personalization
        profile = get_user_profile(user_id, db)
        if profile.get("tone_description"):
            context["tone"] = profile["tone_description"]
        if profile.get("preferred_style"):
            context["past_reply_style"] = {
                "preferred": profile["preferred_style"],
                "edit_rate": profile.get("edit_rate", 0),
            }

        # Check for FAQ auto-reply path
        faq_match = context.get("faq_match")
        if faq_match and faq_match.get("similarity", 0) > 0.80:
            # PATH A: FAQ auto-reply
            result["path"] = "faq_auto"
            log.info(f"PATH A (FAQ auto) for email {email_record.id}: sim={faq_match['similarity']:.2f}")
        else:
            result["path"] = "summarize_reply"

        # ── Agent 4: Reply Generator ──
        effective_gemini_key = gemini_key if gemini_allowed else ""
        effective_hf_key = hf_key if hf_allowed else ""

        replies = await generate_reply(
            email_subject=subject,
            email_body=body,
            sender_name=sender_name,
            context=context,
            gemini_api_key=effective_gemini_key,
            hf_api_key=effective_hf_key,
            user_id=user_id,
        )

        # Record API usage
        service_used = replies.get("ai_service", "local_template")
        if service_used == "gemini":
            record_usage(user_id, "gemini", 150, db)
        elif service_used == "huggingface":
            record_usage(user_id, "huggingface", 500, db)

        # ── Agent 5: Validator ──
        validation = validate_reply(
            replies.get("friendly_reply", ""),
            context,
        )

        draft_content = replies.get("friendly_reply", "")
        if not validation["passed"]:
            log.warning(f"Validation failed for email {email_record.id}: {validation['issues']}")
            # Use template fallback if validation fails
            if validation["confidence"] < 0.3:
                sig = context.get("signature", "")
                draft_content = (
                    f"Hi {sender_name.split()[0] if sender_name != 'the sender' else 'there'},\n\n"
                    f"Thank you for your email. I will review and respond shortly.\n\n"
                    f"{sig if sig else 'Best regards'}"
                )
                service_used = "local_template"

        email_record.draft_reply = draft_content
        email_record.draft_status = "generated"
        email_record.ai_service = service_used
        db.commit()

        # ── Auto-Reply Rules ──
        auto_rules = db.query(AutoReplyRule).filter(
            AutoReplyRule.user_id == user_id
        ).all()

        email_content = f"{subject} {body}".lower()
        for rule in auto_rules:
            if rule.rule_text.lower() in email_content:
                log.info(f"Auto-reply rule matched: '{rule.rule_text}' for email {email_record.id}")
                success = False

                if account.provider == "gmail":
                    success = send_gmail_reply(
                        account, email_record.sender, email_record.subject,
                        email_record.draft_reply, email_record.thread_id,
                        email_record.rfc_message_id or email_record.message_id,
                    )
                elif account.provider == "zoho":
                    success = await send_zoho_reply(
                        account, email_record.sender, email_record.subject,
                        email_record.draft_reply, email_record.thread_id,
                    )

                if success:
                    email_record.draft_status = "auto_sent"
                    email_record.is_read = True
                    db.commit()
                    if account.provider == "gmail" and email_record.thread_id:
                        mark_gmail_as_read(account, email_record.thread_id)
                    break

        latency = time.time() - start_time
        emails_processed_total.labels(user_id=str(user_id), path=result["path"]).inc()
        email_processing_latency_seconds.labels(path=result["path"]).observe(latency)

        log.info(f"Pipeline complete for email {email_record.id}: "
                 f"path={result['path']}, service={service_used}, "
                 f"confidence={validation.get('confidence', 'N/A')}, "
                 f"latency={latency:.2f}s")

        result["service"] = service_used
        result["confidence"] = validation.get("confidence")
        result["latency_seconds"] = round(latency, 2)
        return result

    except Exception as e:
        errors_total.labels(component="ai_router").inc()
        log.error(f"Pipeline error for {provider_email_id}: {e}")
        return {"path": "error", "reason": str(e)}
