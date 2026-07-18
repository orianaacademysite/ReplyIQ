from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.sql import func
from database.connection import Base


class Email(Base):
    __tablename__ = "emails"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    account_id = Column(Integer, ForeignKey("email_accounts.id"), nullable=True)
    message_id = Column(String(500), nullable=True, index=True)
    thread_id = Column(String(500), nullable=True)
    rfc_message_id = Column(String(500), nullable=True)  # Global RFC Message-ID for threading
    sender = Column(String(500), nullable=True)
    sender_name = Column(String(255), nullable=True)
    recipient = Column(String(500), nullable=True)
    subject = Column(String(1000), nullable=True)
    body = Column(Text, nullable=True)
    snippet = Column(String(500), nullable=True)
    ai_summary = Column(Text, nullable=True)
    ai_category = Column(String(100), nullable=True)
    ai_priority = Column(String(50), nullable=True)
    ai_service = Column(String(50), nullable=True)  # gemini, huggingface, fallback
    draft_reply = Column(Text, nullable=True)
    draft_status = Column(String(50), default="none")  # none, generated, edited, sent, auto_sent
    is_read = Column(Boolean, default=False)
    received_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "account_id": self.account_id,
            "message_id": self.message_id,
            "thread_id": self.thread_id,
            "rfc_message_id": self.rfc_message_id,
            "sender": self.sender,
            "sender_name": self.sender_name,
            "recipient": self.recipient,
            "subject": self.subject,
            "body": self.body,
            "snippet": self.snippet,
            "ai_summary": self.ai_summary,
            "ai_category": self.ai_category,
            "ai_priority": self.ai_priority,
            "ai_service": self.ai_service,
            "draft_reply": self.draft_reply,
            "draft_status": self.draft_status,
            "is_read": self.is_read,
            "received_at": self.received_at.isoformat() if self.received_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
