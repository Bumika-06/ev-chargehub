"""Checks the auth and admin APIs. Start the server first (run.py).

Each run adds one test user to your local database.
"""
import json
import time
import urllib.error
import urllib.request

BASE = "http://127.0.0.1:5000/api"
results = []


def call(method, path, body=None, token=None):
    request = urllib.request.Request(BASE + path, method=method)
    if body is not None:
        request.add_header("Content-Type", "application/json")
        request.data = json.dumps(body).encode()
    if token:
        request.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(request) as response:
            return response.status, json.load(response)
    except urllib.error.HTTPError as error:
        return error.code, json.load(error)


def check(name, response, expected_status):
    status, body = response
    passed = status == expected_status
    results.append(passed)
    print(f"{'PASS' if passed else 'FAIL'}  {name} -> {status}")
    if not passed:
        print("     ", body)
    return body


email = f"test{int(time.time())}@example.com"
new_user = {"full_name": "Test User", "email": email, "phone": "9876543210",
            "password": "Secret123", "role": "admin"}

body = check("register", call("POST", "/auth/register", new_user), 201)
created_role = body.get("data", {}).get("user", {}).get("role")
results.append(created_role == "user")
print(f"{'PASS' if created_role == 'user' else 'FAIL'}  sent role is ignored")

check("same email again", call("POST", "/auth/register", new_user), 409)
check("bad input", call("POST", "/auth/register", {"email": "x"}), 400)
check("wrong password", call("POST", "/auth/login",
      {"email": email, "password": "Wrong1234"}), 401)

body = check("user login", call("POST", "/auth/login",
             {"email": email, "password": "Secret123"}), 200)
user_token = body["data"]["token"]
body = check("admin login", call("POST", "/auth/login",
             {"email": "admin@example.com", "password": "Test@123"}), 200)
admin_token = body["data"]["token"]

check("me with token", call("GET", "/auth/me", token=user_token), 200)
check("me without token", call("GET", "/auth/me"), 401)
check("me with bad token", call("GET", "/auth/me", token="abc"), 401)
check("admin list, no token", call("GET", "/admin/users"), 401)
check("admin list, normal user", call("GET", "/admin/users", token=user_token), 403)
check("admin list, admin", call("GET", "/admin/users", token=admin_token), 200)
check("admin search", call("GET", "/admin/users?q=asha&role=user", token=admin_token), 200)
check("details, normal user", call("GET", "/admin/users/2", token=user_token), 403)
check("details, admin", call("GET", "/admin/users/2", token=admin_token), 200)
check("unknown user", call("GET", "/admin/users/999999", token=admin_token), 404)

print(f"\n{sum(results)} of {len(results)} checks passed")
