import requests
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))
from database.connection import SessionLocal
from models.user import User

db = SessionLocal()
user = db.query(User).filter(User.email == "vcodez.matheshwaran@gmail.com").first()
hf_key = user.get_huggingface_key()
db.close()

headers = {"Authorization": f"Bearer {hf_key}"}
url = "https://router.huggingface.co/hf-inference/v1/models"

res = requests.get(url, headers=headers)
print(f"Status: {res.status_code}")
if res.status_code == 200:
    models = res.json()
    data = models.get('data', [])
    print(f"Found {len(data)} models.")
    # Filter for Mistral, Llama, Qwen or generic text-generation
    for m in data:
        mid = m.get('id', '').lower()
        if any(x in mid for x in ['mistral', 'llama', 'qwen', 'gemma', 'phi']):
            print(f"ID: {m.get('id')}")
else:
    print(f"Response: {res.text}")
