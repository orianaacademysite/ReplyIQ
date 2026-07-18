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

headers = {"Authorization": f"Bearer {hf_key}", "Content-Type": "application/json"}

models = [
    "Qwen/Qwen2.5-7B-Instruct",
    "meta-llama/Llama-3.2-1B-Instruct",
    "mistralai/Mistral-7B-Instruct-v0.3"
]

url = "https://router.huggingface.co/hf-inference/v1/chat/completions"

for m in models:
    print(f"Testing {m} at {url}...")
    # For many in-router models, you might need to use the model ID in the request body
    payload = {
        "model": m,
        "messages": [{"role": "user", "content": "Hello. Just say 'Success' if you read this."}],
        "max_tokens": 10
    }
    try:
        res = requests.post(url, headers=headers, json=payload, timeout=15)
        print(f"  Status: {res.status_code}")
        print(f"  Response: {res.text[:200]}")
    except Exception as e:
        print(f"  Error: {e}")
