import os
import time
import uuid
import pytest
import requests

BASE_URL = os.getenv("API_BASE_URL", "http://localhost:5000")


@pytest.fixture
def unique_user():
    suffix = f"{int(time.time())}_{uuid.uuid4().hex[:6]}"
    return {
        "username": f"user_{suffix}",
        "password": "StrongPassword123!",
    }


@pytest.fixture
def auth_headers(unique_user):
    reg_res = requests.post(f"{BASE_URL}/api/auth/register", json=unique_user, timeout=10)
    assert reg_res.status_code in (200, 201), reg_res.text

    login_res = requests.post(f"{BASE_URL}/api/auth/login", json=unique_user, timeout=10)
    assert login_res.status_code == 200, login_res.text

    data = login_res.json()
    token = data.get("access_token") or data.get("token")
    assert token, f"Missing token in login response: {data}"
    return {"Authorization": f"Bearer {token}"}