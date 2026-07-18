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

models = [
    "mistralai/Mistral-7B-Instruct-v0.2",
    "mistralai/Mistral-7B-Instruct-v0.3",
    "HuggingFaceH4/zephyr-7b-beta",
    "facebook/bart-large-mnli"
]

headers = {"Authorization": f"Bearer {hf_key}"}

for m in models:
    url = f"https://api-inference.huggingface.co/models/{m}"
    print(f"Testing {m} at {url}...")
    try:
        # Just a ping or simple generation
        res = requests.post(url, headers=headers, json={"inputs": "Hello"}, timeout=10)
        print(f"  Status: {res.status_code}")
        if res.status_code != 200:
             print(f"  Response: {res.text[:100]}")
    except Exception as e:
        print(f"  Error: {e}")

for m in models:
    url = f"https://router.huggingface.co/hf-inference/models/{m}"
    print(f"Testing {m} at {url}...")
    try:
        res = requests.post(url, headers=headers, json={"inputs": "Hello"}, timeout=10)
        print(f"  Status: {res.status_code}")
        if res.status_code != 200:
             print(f"  Response: {res.text[:100]}")
    except Exception as e:
        print(f"  Error: {e}")
