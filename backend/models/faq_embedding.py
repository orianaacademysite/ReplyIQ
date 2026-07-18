from sqlalchemy import Column, Integer, ForeignKey
from pgvector.sqlalchemy import Vector
from database.connection import Base


class FAQEmbedding(Base):
    __tablename__ = "faq_embeddings"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    faq_id = Column(Integer, ForeignKey("faqs.id"), nullable=False, unique=True, index=True)
    embedding = Column(Vector(384), nullable=False)  # all-MiniLM-L6-v2 outputs 384-dim vectors
