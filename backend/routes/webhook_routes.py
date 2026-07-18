"""
Webhook endpoints for event-driven email processing.
Replaces APScheduler polling with Gmail Pub/Sub and Zoho Webhooks.
"""
import json
import base64
from fastapi import APIRouter, Request, HTTPException, Depends
from sqlalchemy.orm import Session
from database.connection import get_db
from models.email_account import EmailAccount
from models.processed_email import ProcessedEmail
from monitoring.logger import get_logger

router = APIRouter(prefix="/webhooks", tags=["Webhooks"])
log = get_logger("webhooks")


@router.post("/gmail")
async def gmail_webhook(request: Request, db: Session = Depends(get_db)):
    """
    Receive Gmail Pub/Sub push notifications.
    Google sends a POST with a Pub/Sub message containing the historyId.
    """
    try:
        body = await request.json()
        log.info("Gmail webhook received", extra={"task_id": "webhook"})

        # Decode the Pub/Sub message
        message = body.get("message", {})
        if not message:
            raise HTTPException(status_code=400, detail="Missing message")

        data = message.get("data", "")
        if data:
            decoded = base64.b64decode(data).decode("utf-8")
            payload = json.loads(decoded)
            email_address = payload.get("emailAddress", "")
            history_id = payload.get("historyId", "")

            log.info(f"Gmail push: email={email_address}, historyId={history_id}")

            # Find the account
            account = db.query(EmailAccount).filter(
                EmailAccount.email_address == email_address,
                EmailAccount.provider == "gmail",
            ).first()

            if not account:
                log.warning(f"No Gmail account found for {email_address}")
                return {"status": "ignored", "reason": "unknown_account"}

            # Enqueue processing task
            from queue_worker.tasks import process_email_task
            process_email_task.delay(
                user_id=account.user_id,
                account_id=account.id,
                provider_email_id=f"gmail_history_{history_id}",
            )

            log.info(f"Gmail webhook enqueued task for account {account.id}")
            return {"status": "enqueued"}

        return {"status": "ignored", "reason": "no_data"}

    except Exception as e:
        log.error(f"Gmail webhook error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/zoho")
async def zoho_webhook(request: Request, db: Session = Depends(get_db)):
    """
    Receive Zoho Mail webhook notifications.
    Zoho sends event notifications when new emails arrive.
    """
    try:
        body = await request.json()
        log.info("Zoho webhook received", extra={"task_id": "webhook"})

        event_type = body.get("event_type", "")
        account_id_str = body.get("account_id", "")
        email_id = body.get("message_id", "")

        if event_type != "new_email":
            return {"status": "ignored", "reason": f"event_type={event_type}"}

        # Find the account by Zoho account mapping
        # (In production, store Zoho's account ID in EmailAccount)
        account = db.query(EmailAccount).filter(
            EmailAccount.provider == "zoho",
        ).first()

        if not account:
            log.warning("No Zoho account found")
            return {"status": "ignored", "reason": "unknown_account"}

        # Idempotency check
        existing = db.query(ProcessedEmail).filter(
            ProcessedEmail.provider_email_id == email_id,
            ProcessedEmail.user_id == account.user_id,
        ).first()

        if existing:
            return {"status": "ignored", "reason": "already_processed"}

        # Enqueue processing
        from queue_worker.tasks import process_email_task
        process_email_task.delay(
            user_id=account.user_id,
            account_id=account.id,
            provider_email_id=email_id,
        )

        log.info(f"Zoho webhook enqueued task for account {account.id}")
        return {"status": "enqueued"}

    except Exception as e:
        log.error(f"Zoho webhook error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
