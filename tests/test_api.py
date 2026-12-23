import requests

import os

BASE_URL = os.getenv("API_BASE_URL", "http://localhost:5000")

def _create_event(headers=None, is_public=True):
    payload = {
        "title": "Dev to Prod Meetup",
        "description": "Testing API flow",
        "date": "2026-12-30T18:00:00",
        "location": "Online",
        "capacity": 50,
        "is_public": is_public,
        "requires_admin": False,
    }
    return requests.post(
        f"{BASE_URL}/api/events",
        json=payload,
        headers=headers,
        timeout=10,
    )


def _extract_id(payload):
    if isinstance(payload, dict):
        event = payload.get("event", payload)
        return event.get("id") or event.get("event_id")
    return None


# --- Happy Path ---

def test_health_endpoint_returns_healthy():
    res = requests.get(f"{BASE_URL}/api/health", timeout=10)
    assert res.status_code == 200
    assert res.json().get("status") == "healthy"


def test_register_user_creates_new_user(unique_user):
    res = requests.post(f"{BASE_URL}/api/auth/register", json=unique_user, timeout=10)
    assert res.status_code == 201
    body = res.json()
    user_data = body.get("user", body)
    assert user_data.get("username") == unique_user["username"]


def test_login_returns_jwt_token(unique_user):
    reg_res = requests.post(f"{BASE_URL}/api/auth/register", json=unique_user, timeout=10)
    assert reg_res.status_code == 201

    res = requests.post(f"{BASE_URL}/api/auth/login", json=unique_user, timeout=10)
    assert res.status_code == 200
    body = res.json()
    assert body.get("access_token") or body.get("token")


def test_create_public_event_requires_auth_and_succeeds_with_token(auth_headers):
    res = _create_event(headers=auth_headers, is_public=True)
    assert res.status_code == 201
    body = res.json()
    event = body.get("event", body)
    assert event.get("title") == "Dev to Prod Meetup"


def test_rsvp_to_public_event_succeeds_without_auth(auth_headers):
    created = _create_event(headers=auth_headers, is_public=True)
    assert created.status_code == 201
    event_id = _extract_id(created.json())
    assert event_id is not None

    rsvp_res = requests.post(
        f"{BASE_URL}/api/rsvps/event/{event_id}",
        json={"attending": True},
        timeout=10,
    )
    assert rsvp_res.status_code in (200, 201)


# --- Error / Edge Cases ---

def test_duplicate_username_registration_returns_400(unique_user):
    first = requests.post(f"{BASE_URL}/api/auth/register", json=unique_user, timeout=10)
    assert first.status_code == 201

    duplicate = requests.post(f"{BASE_URL}/api/auth/register", json=unique_user, timeout=10)
    assert duplicate.status_code == 400


def test_create_event_without_auth_returns_401():
    res = _create_event(headers=None, is_public=True)
    assert res.status_code == 401


def test_rsvp_to_non_public_event_without_auth_fails(auth_headers):
    created = _create_event(headers=auth_headers, is_public=False)
    assert created.status_code == 201
    event_id = _extract_id(created.json())
    assert event_id is not None

    rsvp_res = requests.post(
        f"{BASE_URL}/api/rsvps/event/{event_id}",
        json={"attending": True},
        timeout=10,
    )
    assert rsvp_res.status_code in (401, 403, 404)