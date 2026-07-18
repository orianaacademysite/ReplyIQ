import requests
import time

print("Sending / GET Request...")
start = time.time()
try:
    res = requests.get(
        "http://127.0.0.1:8000/", 
        timeout=10
    )
    print(f"Status: {res.status_code}")
    print(f"Response: {res.text}")
except Exception as e:
    print(f"Error: {e}")
print(f"Took {time.time() - start:.2f} seconds")

print("\nSending /api/system/status GET Request...")
start = time.time()
try:
    res = requests.get(
        "http://127.0.0.1:8000/api/system/status", 
        timeout=10
    )
    print(f"Status: {res.status_code}")
except Exception as e:
    print(f"Error: {e}")
print(f"Took {time.time() - start:.2f} seconds")
