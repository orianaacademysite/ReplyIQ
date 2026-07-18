from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.sql import func
from database.connection import Base


class ReplyHistory(Base):
    __tablename__ = "reply_history"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    email_id = Column(Integer, ForeignKey("emails.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    selected_style = Column(String(50), nullable=True)  # short, friendly, detailed
    original_draft = Column(Text, nullable=True)
    final_text = Column(Text, nullable=True)
    was_edited = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    def to_dict(self):
        return {
            "id": self.id,
            "email_id": self.email_id,
            "user_id": self.user_id,
            "selected_style": self.selected_style,
            "was_edited": self.was_edited,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
