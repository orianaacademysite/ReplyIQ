from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Date
from sqlalchemy.sql import func
from database.connection import Base


class APIUsage(Base):
    """Per-user daily API usage tracking for cost control."""
    __tablename__ = "api_usage"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    service = Column(String(50), nullable=False)  # 'gemini' or 'huggingface'
    tokens_used = Column(Integer, default=0)
    call_count = Column(Integer, default=0)
    date = Column(Date, nullable=False, index=True)

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "service": self.service,
            "tokens_used": self.tokens_used,
            "call_count": self.call_count,
            "date": self.date.isoformat() if self.date else None,
        }
