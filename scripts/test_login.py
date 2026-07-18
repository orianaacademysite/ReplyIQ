import requests
import time

print("Sending request...")
start = time.time()
try:
    res = requests.post(
        "http://127.0.0.1:8000/api/auth/login", 
        json={"email":"vcodez.matheshwaran@gmail.com", "password":"wrongpassword"},
        timeout=10
    )
    print(f"Status: {res.status_code}")
    print(f"Response: {res.text}")
except Exception as e:
    print(f"Error: {e}")
print(f"Took {time.time() - start:.2f} seconds")
