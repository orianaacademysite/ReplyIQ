from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.sql import func
from database.connection import Base


class KnowledgeBase(Base):
    __tablename__ = "knowledge_base"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True, index=True)
    company_name = Column(String(255), nullable=True, default="")
    tone = Column(String(255), nullable=True, default="Professional and friendly")
    signature = Column(Text, nullable=True, default="")
    business_description = Column(Text, nullable=True, default="")
    # Personalization extensions
    writing_examples = Column(Text, nullable=True, default="")  # Sample replies for tone learning
    industry = Column(String(100), nullable=True)
    intent_keywords = Column(Text, nullable=True, default="")  # Comma-separated intent tags

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "company_name": self.company_name,
            "tone": self.tone,
            "signature": self.signature,
            "business_description": self.business_description,
            "writing_examples": self.writing_examples,
            "industry": self.industry,
            "intent_keywords": self.intent_keywords,
        }


class FAQ(Base):
    __tablename__ = "faqs"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "question": self.question,
            "answer": self.answer,
        }
