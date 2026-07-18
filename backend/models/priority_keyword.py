from sqlalchemy import Column, Integer, String, ForeignKey
from database.connection import Base

class PriorityKeyword(Base):
    __tablename__ = "priority_keywords"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    keyword = Column(String(255), nullable=False)
    priority_level = Column(String(50), nullable=False)  # High, Medium, Low

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "keyword": self.keyword,
            "priority_level": self.priority_level,
        }
