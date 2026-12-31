
from uuid import uuid4


def test_register_user(client):
    unique_email = f"test_{uuid4().hex}@example.com"

    response = client.post(
        "/auth/register",
        json={
            "name": "Niharika",
            "email": unique_email,
            "password": "TestPassword123"
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["name"] == "Niharika"
    assert data["email"] == unique_email
    assert "id" in data


def test_login_invalid_password(client):
    response = client.post(
        "/auth/login",
        json={
            "email": "test_auth@example.com",
            "password": "WrongPassword123"
        }
    )

    assert response.status_code == 401
