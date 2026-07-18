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

models = [
    "Qwen/Qwen2.5-7B-Instruct",
    "facebook/bart-large-mnli"
]

for m in models:
    url = f"https://router.huggingface.co/models/{m}"
    print(f"Testing {m} at {url}...")
    try:
        res = requests.post(url, headers=headers, json={"inputs": "Hello"}, timeout=10)
        print(f"  Status: {res.status_code}")
        print(f"  Response: {res.text[:100]}")
    except Exception as e:
        print(f"  Error: {e}")

# Also try another common one
url = "https://router.huggingface.co/v1/chat/completions"
print(f"Testing ChatCompletions at {url}...")
try:
    res = requests.post(url, headers=headers, json={
        "model": "Qwen/Qwen2.5-7B-Instruct",
        "messages": [{"role": "user", "content": "Hello"}]
    }, timeout=10)
    print(f"  Status: {res.status_code}")
    print(f"  Response: {res.text[:100]}")
except Exception as e:
    print(f"  Error: {e}")
