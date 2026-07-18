import requests
import time

BASE_URL = "http://localhost:8000/api"

def test_signup():
    print("Testing Signup...")
    email = f"test_{int(time.time())}@example.com"
    payload = {
        "name": "Test User",
        "email": email,
        "password": "password123"
    }
    try:
        response = requests.post(f"{BASE_URL}/auth/signup", json=payload)
        print(f"Signup Status: {response.status_code}")
        print(f"Signup Response: {response.text}")
        return email if response.status_code == 200 else None
    except Exception as e:
        print(f"Signup Error: {e}")
        return None

def test_login(email):
    print(f"\nTesting Login with {email}...")
    payload = {
        "email": email,
        "password": "password123"
    }
    try:
        response = requests.post(f"{BASE_URL}/auth/login", json=payload)
        print(f"Login Status: {response.status_code}")
        print(f"Login Response: {response.text}")
    except Exception as e:
        print(f"Login Error: {e}")

if __name__ == "__main__":
    email = test_signup()
    if email:
        test_login(email)
    else:
        # Try login with a known account if signup failed
        test_login("vcodez.matheshwaran@gmail.com")
