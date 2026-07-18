import requests

data = {
    "name": "Matheshwaran",
    "email": "vcodez.matheshwaran@gmail.com",
    "password": "password123"
}

resp = requests.post("http://localhost:8000/api/auth/signup", json=data)
print(resp.status_code)
print(resp.text)
