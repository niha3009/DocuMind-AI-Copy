
from uuid import uuid4


def get_auth_token(client):
    email = f"document_test_{uuid4().hex}@example.com"

    client.post(
        "/auth/register",
        json={
            "name": "Niharika",
            "email": email,
            "password": "TestPassword123"
        }
    )

    login_response = client.post(
        "/auth/login",
        json={
            "email": email,
            "password": "TestPassword123"
        }
    )

    assert login_response.status_code == 200

    return login_response.json()["access_token"]


def upload_test_pdf(client, headers):
    return client.post(
        "/api/documents/upload",
        headers=headers,
        files={
            "file": (
                "temporary_test.pdf",
                b"%PDF-1.4\nTemporary test PDF content",
                "application/pdf"
            )
        }
    )


def test_get_documents_without_token(client):
    response = client.get("/api/documents/")
    assert response.status_code == 401


def test_get_document_without_token(client):
    response = client.get("/api/documents/3")
    assert response.status_code == 401


def test_upload_without_token(client):
    response = client.post("/api/documents/upload")
    assert response.status_code == 401


def test_upload_invalid_file_without_token(client):
    response = client.post(
        "/api/documents/upload",
        files={
            "file": (
                "sample.txt",
                b"This is not a PDF file",
                "text/plain"
            )
        }
    )
    assert response.status_code == 401


def test_delete_document_without_token(client):
    response = client.delete("/api/documents/3")
    assert response.status_code == 401


def test_update_document_status_without_token(client):
    response = client.patch(
        "/api/documents/3/status",
        json={"status": "processed"}
    )
    assert response.status_code == 401


def test_get_documents_with_token(client):
    token = get_auth_token(client)

    response = client.get(
        "/api/documents/",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_upload_without_file_with_token(client):
    token = get_auth_token(client)

    response = client.post(
        "/api/documents/upload",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 422


def test_upload_invalid_file_with_token(client):
    token = get_auth_token(client)

    response = client.post(
        "/api/documents/upload",
        headers={"Authorization": f"Bearer {token}"},
        files={
            "file": (
                "sample.txt",
                b"This is not a PDF file",
                "text/plain"
            )
        }
    )

    assert response.status_code == 400


def test_get_document_with_token(client):
    token = get_auth_token(client)
    headers = {"Authorization": f"Bearer {token}"}

    upload_response = upload_test_pdf(client, headers)
    assert upload_response.status_code == 200

    document_id = upload_response.json()["document_id"]

    response = client.get(
        f"/api/documents/{document_id}",
        headers=headers
    )

    assert response.status_code == 200


def test_update_document_status_with_token(client):
    token = get_auth_token(client)
    headers = {"Authorization": f"Bearer {token}"}

    upload_response = upload_test_pdf(client, headers)
    document_id = upload_response.json()["document_id"]

    response = client.patch(
        f"/api/documents/{document_id}/status",
        headers=headers,
        json={"status": "processed"}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "processed"


def test_get_nonexistent_document_with_token(client):
    token = get_auth_token(client)

    response = client.get(
        "/api/documents/999999",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 404


def test_update_nonexistent_document_with_token(client):
    token = get_auth_token(client)

    response = client.patch(
        "/api/documents/999999/status",
        headers={"Authorization": f"Bearer {token}"},
        json={"status": "processed"}
    )

    assert response.status_code == 404


def test_delete_document_with_token(client):
    token = get_auth_token(client)
    headers = {"Authorization": f"Bearer {token}"}

    upload_response = upload_test_pdf(client, headers)
    assert upload_response.status_code == 200

    document_id = upload_response.json()["document_id"]

    delete_response = client.delete(
        f"/api/documents/{document_id}",
        headers=headers
    )

    assert delete_response.status_code == 200

    get_response = client.get(
        f"/api/documents/{document_id}",
        headers=headers
    )

    assert get_response.status_code == 404
