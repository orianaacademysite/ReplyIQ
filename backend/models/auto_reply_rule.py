from sqlalchemy import Column, Integer, String, ForeignKey, Text
from database.connection import Base

class AutoReplyRule(Base):
    __tablename__ = "auto_reply_rules"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    rule_text = Column(Text, nullable=False) # The keyword or core idea

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "rule_text": self.rule_text,
        }
