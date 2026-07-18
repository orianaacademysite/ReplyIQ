from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, SmallInteger
from sqlalchemy.sql import func
from database.connection import Base
from utils.security import encrypt_value, decrypt_value


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    gemini_api_key_enc = Column(Text, nullable=True)
    huggingface_api_key_enc = Column(Text, nullable=True)
    gemini_quota_exceeded = Column(Boolean, default=False)
    gemini_available = Column(Boolean, default=True)
    gemini_checked_at = Column(DateTime(timezone=True), nullable=True)
    gemini_key_updated_at = Column(DateTime(timezone=True), nullable=True)
    hf_key_updated_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    # Cold-start personalization
    industry = Column(String(100), nullable=True)
    default_tone_preset = Column(String(50), default="professional")  # professional, friendly, concise, technical
    # Multi-tenant rate limits
    daily_gemini_limit = Column(SmallInteger, default=50)
    daily_hf_limit = Column(SmallInteger, default=200)

    def set_gemini_key(self, value: str):
        self.gemini_api_key_enc = encrypt_value(value)
        self.gemini_key_updated_at = func.now()

    def get_gemini_key(self) -> str:
        return decrypt_value(self.gemini_api_key_enc)

    def set_huggingface_key(self, value: str):
        self.huggingface_api_key_enc = encrypt_value(value)
        self.hf_key_updated_at = func.now()

    def get_huggingface_key(self) -> str:
        return decrypt_value(self.huggingface_api_key_enc)

    def to_dict(self):
        def format_dt(dt):
            if not dt: return None
            try: return dt.isoformat()
            except: return str(dt)

        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "has_gemini_key": bool(self.gemini_api_key_enc),
            "has_huggingface_key": bool(self.huggingface_api_key_enc),
            "gemini_key_updated_at": format_dt(self.gemini_key_updated_at),
            "hf_key_updated_at": format_dt(self.hf_key_updated_at),
            "created_at": format_dt(self.created_at),
            "industry": self.industry,
            "default_tone_preset": self.default_tone_preset,
            "daily_gemini_limit": self.daily_gemini_limit,
            "daily_hf_limit": self.daily_hf_limit,
            "gemini_available": self.gemini_available,
            "gemini_checked_at": format_dt(self.gemini_checked_at),
        }
