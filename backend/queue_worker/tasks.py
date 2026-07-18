"""
Celery tasks for async email processing pipeline.
All heavy operations (email parsing, AI calls, embeddings) run here.
"""
import asyncio
from celery import shared_task
from celery.utils.log import get_task_logger
from datetime import datetime, timezone

logger = get_task_logger(__name__)


def _run_async(coro):
    """Helper to run async code inside a sync Celery task."""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


@shared_task(bind=True, max_retries=3, default_retry_delay=10)
def process_email_task(self, user_id: int, account_id: int, provider_email_id: str):
    """
    Main email processing pipeline task.
    Handles: idempotency check → parse → classify → summarize → draft → validate.
    """
    from database.connection import SessionLocal
    from models.processed_email import ProcessedEmail
    from monitoring.logger import get_logger

    log = get_logger("process_email_task")
    db = SessionLocal()

    try:
        # ── Idempotency Check ──
        existing = db.query(ProcessedEmail).filter(
            ProcessedEmail.provider_email_id == provider_email_id,
            ProcessedEmail.user_id == user_id,
        ).first()

        if existing:
            log.info(f"Skipping already-processed email: {provider_email_id}", extra={
                "user_id": user_id, "email_id": provider_email_id
            })
            return {"status": "skipped", "reason": "already_processed"}

        # ── Mark as processing ──
        processed = ProcessedEmail(
            provider_email_id=provider_email_id,
            user_id=user_id,
            processed_at=datetime.now(timezone.utc),
        )
        db.add(processed)
        db.commit()

        # ── Delegate to AI Router ──
        from ai_router import route_email
        result = _run_async(route_email(user_id, account_id, provider_email_id, db))

        log.info(f"Email processed successfully: {provider_email_id}", extra={
            "user_id": user_id,
            "result_path": result.get("path", "unknown"),
        })
        return {"status": "processed", "result": result}

    except Exception as exc:
        log.error(f"Email processing failed: {provider_email_id} - {exc}", extra={
            "user_id": user_id,
        })
        db.rollback()
        # Retry with exponential backoff
        raise self.retry(exc=exc, countdown=10 * (2 ** self.request.retries))

    finally:
        db.close()


@shared_task(bind=True, max_retries=2, default_retry_delay=5)
def generate_embedding_task(self, text: str, record_type: str, record_id: int):
    """
    Generate and store embedding for a text (email body or FAQ question).
    record_type: 'email' or 'faq'
    """
    from database.connection import SessionLocal
    from embeddings.embedding_service import generate_embedding
    from monitoring.logger import get_logger

    log = get_logger("generate_embedding_task")
    db = SessionLocal()

    try:
        embedding = generate_embedding(text)

        if record_type == "email":
            from models.email_embedding import EmailEmbedding
            record = EmailEmbedding(email_id=record_id, embedding=embedding)
        elif record_type == "faq":
            from models.faq_embedding import FAQEmbedding
            record = FAQEmbedding(faq_id=record_id, embedding=embedding)
        else:
            log.warning(f"Unknown record_type: {record_type}")
            return {"status": "error", "reason": "unknown_record_type"}

        db.add(record)
        db.commit()
        log.info(f"Embedding stored for {record_type}:{record_id}")
        return {"status": "stored", "type": record_type, "id": record_id}

    except Exception as exc:
        log.error(f"Embedding generation failed for {record_type}:{record_id} - {exc}")
        db.rollback()
        raise self.retry(exc=exc)
    finally:
        db.close()


@shared_task
def cleanup_dead_letters_task():
    """Periodic cleanup of stale processed_email records older than 30 days."""
    from database.connection import SessionLocal
    from models.processed_email import ProcessedEmail
    from datetime import timedelta
    from monitoring.logger import get_logger

    log = get_logger("cleanup_dead_letters")
    db = SessionLocal()

    try:
        cutoff = datetime.now(timezone.utc) - timedelta(days=30)
        deleted = db.query(ProcessedEmail).filter(
            ProcessedEmail.processed_at < cutoff
        ).delete()
        db.commit()
        log.info(f"Cleaned up {deleted} stale processed_email records")
        return {"deleted": deleted}
    except Exception as exc:
        log.error(f"Cleanup failed: {exc}")
        db.rollback()
    finally:
        db.close()


@shared_task
def probe_ai_providers():
    """
    Periodic task: re-probe Gemini availability for all users with keys.
    Clears quota_exceeded flags if the API is responsive again.
    """
    from database.connection import SessionLocal
    from models.user import User
    from utils.ai_health import check_gemini_availability
    from monitoring.logger import get_logger

    log = get_logger("probe_ai_providers")
    db = SessionLocal()

    try:
        # Only probe users who have a Gemini key configured
        users = db.query(User).filter(
            User.gemini_api_key_enc.isnot(None),
            User.gemini_api_key_enc != "",
        ).all()

        log.info(f"Probing Gemini for {len(users)} user(s)...")

        for user in users:
            try:
                available = _run_async(check_gemini_availability(user.id, db))
                log.info(f"User {user.id}: Gemini available={available}")
            except Exception as e:
                log.warning(f"User {user.id}: Probe error: {e}")

        log.info("AI provider probe complete.")
    except Exception as exc:
        log.error(f"Probe task failed: {exc}")
    finally:
        db.close()

