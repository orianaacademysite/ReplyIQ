import os
import asyncio
from datetime import datetime, timezone, timedelta
import re
from sqlalchemy.orm import Session
from database.connection import SessionLocal
from models.email import Email
from models.email_account import EmailAccount
from models.knowledge_base import KnowledgeBase, FAQ
from models.priority_keyword import PriorityKeyword
from models.auto_reply_rule import AutoReplyRule
from models.user import User
from ai_services.huggingface_service import process_email_lightweight
from ai_services.gemini_service import generate_reply, build_knowledge_context, LARGE_EMAIL_THRESHOLD
from email_services.gmail_service import fetch_gmail_messages, send_gmail_reply, mark_gmail_as_read
from email_services.zoho_service import fetch_zoho_messages, send_zoho_reply

# Categories to skip for auto-draft generation
SKIP_DRAFT_CATEGORIES = ["Newsletter", "Promotion", "Notification", "Manual Reply Required"]

# Generic email domains — these are not treated as high-priority business senders
GENERIC_DOMAINS = ["gmail.com", "yahoo.com", "outlook.com", "hotmail.com", "icloud.com", "aol.com"]


async def check_new_emails(user_id: int = None):
    """Poll connected email accounts (all or specific user) for new emails."""
    db = SessionLocal()
    try:
        query = db.query(EmailAccount)
        if user_id:
            query = query.filter(EmailAccount.user_id == user_id)
        accounts = query.all()
        print(f"[Monitor] Checking {len(accounts)} account(s).", flush=True)

        for account in accounts:
            try:
                print(f"[Monitor] Polling: {account.email_address} ({account.provider})", flush=True)

                if account.provider == "gmail":
                    # Gmail service is synchronous, must run in a thread to avoid blocking the event loop
                    messages = await asyncio.to_thread(fetch_gmail_messages, account, max_results=50)
                elif account.provider == "zoho":
                    # Zoho service is already async
                    messages = await fetch_zoho_messages(account, max_results=50)
                else:
                    print(f"[Monitor] Unknown provider: {account.provider}", flush=True)
                    continue

                print(f"[Monitor] Fetched {len(messages)} messages for {account.email_address}", flush=True)

                for msg in messages:
                    # Refresh user to pick up new API keys or quota resets immediately
                    # Refresh user object in a thread if needed, or just use DB session
                    # For simplicity, we wrap the sync DB calls in to_thread
                    user = await asyncio.to_thread(
                        lambda: db.query(User).filter(User.id == account.user_id).first()
                    )
                    if not user:
                        print(f"[Monitor] User not found for account {account.id}")
                        continue
                    
                    gemini_key = user.get_gemini_key()
                    hf_key = user.get_huggingface_key()
                    try:
                        # Skip already-processed emails
                        existing = await asyncio.to_thread(
                            lambda: db.query(Email).filter(
                                Email.message_id == msg["message_id"],
                                Email.user_id == account.user_id,
                            ).first()
                        )
                        if existing:
                            continue

                        print(f"[Monitor] PROCESSING NEW EMAIL: {msg['message_id']}", flush=True)

                        # Safe subject printing for Windows consoles
                        subject_raw = str(msg.get('subject') or 'No Subject')
                        subject_safe = subject_raw.encode('ascii', 'ignore').decode('ascii')
                        print(f"[Monitor] New email: {msg['message_id']} - {subject_safe}", flush=True)

                        body = msg.get("body", "")

                        # ── Large Email Guard ─────────────────────────────────────────────
                        # - Large Email Guard ---------------------------------------------
                        # Optimization: if email body exceeds threshold, skip Gemini entirely.
                        # Use only HuggingFace for summarization and flag as manual review.
                        is_large_email = len(body) > LARGE_EMAIL_THRESHOLD
                        if is_large_email:
                            print(
                                f"[Monitor] Large email detected ({len(body)} chars > {LARGE_EMAIL_THRESHOLD}). "
                                "Skipping Gemini - flagging as 'Manual Reply Required'.", flush=True
                            )

                        # - HuggingFace Processing (always runs) --------------------------
                        ai_result = await process_email_lightweight(
                            msg.get("subject", ""),
                            body,
                            hf_key
                        )

                        # Override category to "Manual Reply Required" for large emails
                        if is_large_email:
                            ai_result["category"] = "Manual Reply Required"

                        # - Timestamp Parsing ---------------------------------------------
                        received_at = None
                        if msg.get("received_at"):
                            try:
                                ts = int(msg["received_at"])
                                received_at = datetime.fromtimestamp(ts / 1000, tz=timezone.utc)
                            except (ValueError, TypeError):
                                received_at = datetime.now(timezone.utc)

                        # - Sender Parsing ------------------------------------------------
                        sender = msg.get("sender", "")
                        sender_email = ""
                        if "<" in sender:
                            sender_email = sender.split("<")[1].split(">")[0].strip()
                            sender_name = sender.split("<")[0].strip().strip('"')
                        else:
                            sender_email = sender.strip()
                            sender_name = sender.split("@")[0]

                        sender_domain = sender_email.split("@")[1].lower() if "@" in sender_email else ""

                        # - Skip Own Sent Emails -------------------------------------------
                        # Fix: Prevent processing our own auto-replies as new emails
                        if sender_email.lower() == account.email_address.lower():
                            print(f"[Monitor] Skipping own sent email: {msg['message_id']}", flush=True)
                            continue

                        # - No-Reply Detection --------------------------------------------
                        is_no_reply = "no-reply" in sender_email.lower() or "noreply" in sender_email.lower()
                        if not is_no_reply:
                            content_lower = (msg.get("subject", "") + " " + body).lower()
                            if "no-reply" in content_lower or "noreply" in content_lower:
                                is_no_reply = True

                        if is_no_reply:
                            ai_result["category"] = "Notification"
                            print(f"[Monitor] No-reply detected. Categorizing as Notification.", flush=True)

                        # - Custom Priority Keywords (highest precedence) ------------------
                        user_keywords = await asyncio.to_thread(
                            lambda: db.query(PriorityKeyword).filter(
                                PriorityKeyword.user_id == account.user_id
                            ).all()
                        )

                        custom_priority = None
                        email_content_full = (str(msg.get("subject", "")) + " " + str(body)).lower()
                        for pk in user_keywords:
                            if str(pk.keyword).lower() in email_content_full:
                                custom_priority = pk.priority_level
                                print(f"[Monitor] Keyword match: '{pk.keyword}' -> {pk.priority_level}", flush=True)
                                break

                        if custom_priority:
                            ai_result["priority"] = custom_priority
                        elif sender_domain and sender_domain not in GENERIC_DOMAINS and not is_no_reply and not is_large_email:
                            # Professional domain = escalate to High priority (except large emails)
                            ai_result["priority"] = "High"
                            print(f"[Monitor] Professional domain @{sender_domain} -> High priority.", flush=True)

                        # - Save Email Record ---------------------------------------------
                        email_record = Email(
                            user_id=account.user_id,
                            account_id=account.id,
                            message_id=msg.get("message_id"),
                            thread_id=msg.get("thread_id"),
                            rfc_message_id=msg.get("rfc_message_id"),
                            sender=sender,
                            sender_name=sender_name,
                            recipient=msg.get("recipient"),
                            subject=msg.get("subject"),
                            body=body,
                            snippet=msg.get("snippet"),
                            ai_summary=ai_result.get("summary", ""),
                            ai_category=ai_result.get("category", "Other"),
                            ai_priority=ai_result.get("priority", "Medium"),
                            ai_service=ai_result.get("ai_service"),
                            draft_status="none",
                            is_read=False,
                            received_at=received_at,
                        )
                        print(f"[Monitor] Saving email record...", flush=True)
                        
                        def save_email():
                            db.add(email_record)
                            db.flush()
                            # Double-check for duplicates after flush
                            dup_count = db.query(Email).filter(
                                Email.message_id == msg["message_id"],
                                Email.user_id == account.user_id,
                            ).count()
                            if dup_count > 1:
                                db.rollback()
                                return False
                            db.commit()
                            db.refresh(email_record)
                            return True

                        success_save = await asyncio.to_thread(save_email)
                        if not success_save:
                            continue
                            
                        print(f"[Monitor] Record saved. ID: {email_record.id}. Category: {email_record.ai_category}", flush=True)

                        # ── Auto-Draft Generation ─────────────────────────────────────────
                        print(f"[Monitor] Checking if draft should be generated for {email_record.id}...", flush=True)
                        # Skip draft for newsletters, promotions, notifications, and large emails.
                        if email_record.ai_category not in SKIP_DRAFT_CATEGORIES:
                            print(f"[Monitor] Draft generation allowed for {email_record.id}. Fetching KB/FAQs...", flush=True)
                            
                            def fetch_kb_data():
                                kb = db.query(KnowledgeBase).filter(
                                    KnowledgeBase.user_id == account.user_id
                                ).first()
                                faqs = db.query(FAQ).filter(
                                    FAQ.user_id == account.user_id
                                ).all()
                                return kb, faqs

                            kb, faqs = await asyncio.to_thread(fetch_kb_data)

                            # FAQ keyword matching
                            matched_faq_answer = ""
                            email_content = (email_record.subject + " " + email_record.body).lower()
                            # Clean up email content for better matching (handle smart quotes and apostrophes)
                            email_content = email_content.replace("'", "'").replace("’", "'").replace("‘", "'").replace("'", "'")
                            
                            for faq in faqs:
                                # Split by common separators to get keyword list
                                raw_keywords = faq.question.lower().replace(" or ", ",").replace("/", ",").split(",")
                                for kw in raw_keywords:
                                    kw = kw.strip()
                                    if len(kw) > 3 and kw in email_content:
                                        print(f"[Monitor] FAQ match (keyword): {kw}")
                                        matched_faq_answer = faq.answer
                                        break
                                if matched_faq_answer: break

                            signature = kb.signature if kb and kb.signature else ""
                            kb_context = build_knowledge_context(kb, faqs if not matched_faq_answer else [])
                            
                            # Use the actual email's date for accurate FAQ placeholders
                            email_date_str = received_at.strftime("%A, %B %d, %Y") if received_at else datetime.now().strftime("%A, %B %d, %Y")
                            current_date_str = datetime.now().strftime("%d %B %Y")

                            # Pre-process {date} in FAQ answer if present
                            if matched_faq_answer and "{date}" in matched_faq_answer:
                                matched_faq_answer = matched_faq_answer.replace("{date}", email_date_str)
                                print(f"[Monitor] Replaced {{date}} placeholder with: {email_date_str}")

                            # - Draft Generation Mode -----------------------------------------
                            print(f"[Monitor] Starting draft generation for email {email_record.id}...", flush=True)
                            if matched_faq_answer:
                                # 100% reliability: Use FAQ template directly to avoid AI rephrasing
                                print(f"[Monitor] Using FAQ template directly for email {email_record.id}", flush=True)
                                friendly_body = f"Hi {email_record.sender_name or 'there'},\n\n{matched_faq_answer}"
                                if signature:
                                    friendly_body = f"{friendly_body}\n\n{signature}"
                                    
                                replies = {
                                    "friendly_reply": friendly_body,
                                    "short_reply": friendly_body, # Simplified for FAQ
                                    "detailed_reply": friendly_body,
                                    "ai_service": "faq_template"
                                }
                            else:
                                # - Optimization: pass AI summary to Gemini
                                # Gemini now receives the compact HF summary + first 600 chars of body
                                # instead of the full email body, significantly reducing token usage.
                                print(f"[Monitor] Calling generate_reply for email {email_record.id}...", flush=True)
                                replies = await generate_reply(
                                    email_record.subject or "",
                                    email_record.body or "",
                                    email_record.sender_name or "the sender",
                                    knowledge_context=kb_context,
                                    faq_context=matched_faq_answer,
                                    signature=signature,
                                    current_date=current_date_str,
                                    ai_summary=email_record.ai_summary or "",
                                    gemini_api_key=gemini_key,
                                    hf_api_key=hf_key,
                                    user_id=user.id
                                )
                                print(f"[Monitor] generate_reply returned for email {email_record.id}. Service: {replies.get('ai_service')}", flush=True)

                            draft_content = replies.get("friendly_reply", "")
                            if not draft_content:
                                print(f"[Monitor] WARNING: Empty draft_reply for email {email_record.id}", flush=True)
                            
                            email_record.draft_reply = draft_content
                            email_record.draft_status = "generated"
                            # Set service metadata if Gemini was used or fell back
                            if replies.get("ai_service"):
                                email_record.ai_service = replies["ai_service"]
                                
                            await asyncio.to_thread(db.commit)
                            print(f"[Monitor] Draft generated for email {email_record.id} using {email_record.ai_service}.", flush=True)

                            # - Auto-Reply Rules (immediate send)
                            auto_rules = db.query(AutoReplyRule).filter(
                                AutoReplyRule.user_id == account.user_id
                            ).all()

                            for rule in auto_rules:
                                # Ensure rule text is safe for printing
                                safe_rule_text = str(rule.rule_text).encode('ascii', 'ignore').decode('ascii')
                                if rule.rule_text.lower() in email_content:
                                    print(f"[Monitor] AutoReply rule matched: '{rule.rule_text}'", flush=True)
                                    success = False
                                    if account.provider == "gmail":
                                        success = send_gmail_reply(
                                            account,
                                            email_record.sender,
                                            email_record.subject,
                                            email_record.draft_reply,
                                            email_record.thread_id,
                                            email_record.rfc_message_id or email_record.message_id,
                                        )
                                    elif account.provider == "zoho":
                                        success = await send_zoho_reply(
                                            account,
                                            email_record.sender,
                                            email_record.subject,
                                            email_record.draft_reply,
                                            email_record.thread_id,
                                        )

                                    if success:
                                        email_record.draft_status = "auto_sent"
                                        email_record.is_read = True
                                        await asyncio.to_thread(db.commit)
                                        print(f"[Monitor] AutoReply sent for email {email_record.id}", flush=True)

                                        if account.provider == "gmail" and email_record.thread_id:
                                            await asyncio.to_thread(mark_gmail_as_read, account, email_record.thread_id)

                                        break
                                    else:
                                        print(f"[Monitor] AutoReply failed for email {email_record.id}", flush=True)

                    except Exception as msg_err:
                        print(f"[Monitor] Error processing message {msg.get('message_id')}: {msg_err}", flush=True)
                        continue

            except Exception as e:
                print(f"[Monitor] Error for account {account.id}: {e}", flush=True)
                continue

    except Exception as e:
        print(f"[Monitor] Critical error: {e}", flush=True)
    finally:
        db.close()


def run_email_monitor():
    """Synchronous wrapper for the async email monitor (called by APScheduler)."""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        loop.run_until_complete(check_new_emails())
    finally:
        loop.close()


if __name__ == "__main__":
    run_email_monitor()
