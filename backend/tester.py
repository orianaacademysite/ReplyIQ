import requests
import time

print("Sending login request...")
start = time.time()
try:
    res = requests.post(
        "http://localhost:8000/api/auth/login",
        json={"email": "vcodez.matheshwaran@gmail.com", "password": "password123"},
        timeout=10
    )
    print(f"Status: {res.status_code}")
    print(f"Response: {res.text}")
except Exception as e:
    print(f"Request failed: {e}")
print(f"Time taken: {time.time() - start:.2f}s")
