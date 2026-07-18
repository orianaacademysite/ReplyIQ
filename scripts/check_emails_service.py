import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from database.connection import SessionLocal
from models.email import Email

db = SessionLocal()
emails = db.query(Email).order_by(Email.received_at.desc()).limit(20).all()

print(f"{'ID':<5} | {'Service':<15} | {'Category':<20} | {'Subject':<30}")
print("-" * 80)
for e in emails:
    print(f"{e.id:<5} | {str(e.ai_service):<15} | {str(e.ai_category):<20} | {str(e.subject)[:30]:<30}")

db.close()
