import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from database.connection import SessionLocal
from models.user import User

db = SessionLocal()
users = db.query(User).all()

for u in users:
    g_key = u.get_gemini_key()
    h_key = u.get_huggingface_key()
    print(f"User: {u.email}")
    print(f"  Gemini key length: {len(g_key)}")
    if g_key:
        print(f"  Gemini key starts with: {g_key[:5]}...")
    print(f"  HF key length: {len(h_key)}")
    if h_key:
        print(f"  HF key starts with: {h_key[:5]}...")

db.close()
