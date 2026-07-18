import requests
import os

headers = {"Authorization": f"Bearer {os.getenv('HF_TOKEN')}"} # I'll just try without or I'll get it from DB
url = "https://router.huggingface.co/hf-inference/v1/models"
# Wait, let's try the one from search: https://router.huggingface.co/v1/models
res = requests.get("https://router.huggingface.co/hf-inference/v1/models")
print(f"Status: {res.status_code}")
if res.status_code == 200:
    models = res.json()
    print(f"Found {len(models.get('data', []))} models.")
    for m in models.get('data', [])[:50]:
        print(f"ID: {m.get('id')}")
else:
    print(f"Response: {res.text}")
