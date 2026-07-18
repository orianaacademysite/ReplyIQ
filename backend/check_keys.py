import os
from database.connection import SessionLocal
from models.user import User
from dotenv import load_dotenv

load_dotenv()

db = SessionLocal()
user = db.query(User).filter(User.email == "vcodez.matheshwaran@gmail.com").first()
if user:
    print("User found:")
    gemini = user.get_gemini_key()
    hf = user.get_huggingface_key()
    print(f"Gemini Key: '{gemini}' (len: {len(gemini) if gemini else 0})")
    print(f"HF Key: '{hf}' (len: {len(hf) if hf else 0})")
else:
    print("User not found.")
db.close()
