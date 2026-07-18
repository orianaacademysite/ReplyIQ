import sys
import os

# Add backend directory to path so we can import modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from database.connection import SessionLocal
from models.user import User

db = SessionLocal()
users = db.query(User).all()
print(f"Found {len(users)} users.")
for u in users:
    print(f"ID: {u.id}, Email: {u.email}, Hash: {u.password_hash[:20]}...")
db.close()
