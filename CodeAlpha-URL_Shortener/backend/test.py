import requests

session = requests.Session()

headers = {
    "Content-Type": "application/json"
}

# REGISTER
session.post(
    "http://127.0.0.1:5000/api/register",
    json={"username": "john", "password": "1234"},
    headers=headers
)

# LOGIN
login_response = session.post(
    "http://127.0.0.1:5000/api/login",
    json={"username": "john", "password": "1234"},
    headers=headers
)

print("Login status:", login_response.status_code)
print("Login response:", login_response.text)

# STOP if login failed
if login_response.status_code != 200:
    exit()

# SHORTEN
shorten_response = session.post(
    "http://127.0.0.1:5000/api/shorten",
    json={"url": "https://www.google.com"},
    headers=headers
)

print("Shorten:", shorten_response.json())
