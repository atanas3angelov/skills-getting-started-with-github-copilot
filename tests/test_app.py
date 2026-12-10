import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def test_activity(monkeypatch):
    activity = {
        "description": "Test activity",
        "schedule": "Test schedule",
        "max_participants": 5,
        "participants": ["student@example.com"],
    }
    monkeypatch.setitem(activities, "Test Activity", activity)
    return activity


def test_root_redirects_to_static_index(client):
    response = client.get("/", follow_redirects=False)

    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_get_activities_includes_activity(client, test_activity):
    response = client.get("/activities")

    assert response.status_code == 200
    assert response.json()["Test Activity"] == test_activity


def test_signup_student_for_activity(client, test_activity):
    response = client.post(
        "/activities/Test%20Activity/signup",
        params={"email": "new@example.com"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": "Signed up new@example.com for Test Activity"
    }
    assert test_activity["participants"] == [
        "student@example.com",
        "new@example.com",
    ]


def test_signup_student_for_unknown_activity(client):
    response = client.post(
        "/activities/Unknown%20Activity/signup",
        params={"email": "student@example.com"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_signup_student_already_signed_up(client, test_activity):
    response = client.post(
        "/activities/Test%20Activity/signup",
        params={"email": "student@example.com"},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up for this activity"
    assert test_activity["participants"] == ["student@example.com"]


def test_unregister_student_from_activity(client, test_activity):
    response = client.delete(
        "/activities/Test%20Activity/signup",
        params={"email": "student@example.com"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": "Unregistered student@example.com from Test Activity"
    }
    assert test_activity["participants"] == []


def test_unregister_student_from_unknown_activity(client):
    response = client.delete(
        "/activities/Unknown%20Activity/signup",
        params={"email": "student@example.com"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_student_not_signed_up(client, test_activity):
    response = client.delete(
        "/activities/Test%20Activity/signup",
        params={"email": "other@example.com"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Student is not signed up for this activity"
    assert test_activity["participants"] == ["student@example.com"]
