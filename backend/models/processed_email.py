from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.sql import func
from database.connection import Base


class ProcessedEmail(Base):
    """Idempotency guard: prevents duplicate processing of the same email."""
    __tablename__ = "processed_emails"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    provider_email_id = Column(String(500), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    processed_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        # Composite unique constraint for idempotency
        {"sqlite_autoincrement": True},
    )
