"""Small helper functions used by the check scripts."""
import json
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


def login(email, password):
    status, body = call("POST", "/auth/login", {"email": email, "password": password})
    if status != 200:
        raise SystemExit(f"Could not log in as {email}: {body}")
    return body["data"]["token"]


def summary():
    print(f"\n{sum(results)} of {len(results)} checks passed")
