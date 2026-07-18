from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.sql import func
from database.connection import Base


class EmailThread(Base):
    __tablename__ = "email_threads"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    thread_id = Column(String(500), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    last_context_summary = Column(Text, nullable=True)
    message_count = Column(Integer, default=1)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    def to_dict(self):
        return {
            "id": self.id,
            "thread_id": self.thread_id,
            "user_id": self.user_id,
            "last_context_summary": self.last_context_summary,
            "message_count": self.message_count,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
