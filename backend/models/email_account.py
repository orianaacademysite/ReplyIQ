import os
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.sql import func


from database.connection import Base
from utils.security import encrypt_value, decrypt_value


class EmailAccount(Base):
    __tablename__ = "email_accounts"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    provider = Column(String(50), nullable=False)  # 'gmail' or 'zoho'
    email_address = Column(String(255), nullable=True)
    client_id = Column(String(500), nullable=True)
    client_secret_encrypted = Column(Text, nullable=True)
    access_token_encrypted = Column(Text, nullable=True)
    refresh_token_encrypted = Column(Text, nullable=True)
    connected_at = Column(DateTime(timezone=True), server_default=func.now())

    def set_client_secret(self, value: str):
        self.client_secret_encrypted = encrypt_value(value)

    def get_client_secret(self) -> str:
        return decrypt_value(self.client_secret_encrypted)

    def set_access_token(self, value: str):
        self.access_token_encrypted = encrypt_value(value)

    def get_access_token(self) -> str:
        return decrypt_value(self.access_token_encrypted)

    def set_refresh_token(self, value: str):
        self.refresh_token_encrypted = encrypt_value(value)

    def get_refresh_token(self) -> str:
        return decrypt_value(self.refresh_token_encrypted)

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "provider": self.provider,
            "email_address": self.email_address,
            "connected_at": self.connected_at.isoformat() if self.connected_at else None,
        }
