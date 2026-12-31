
from uuid import uuid4


def get_auth_token(client):
    email = f"qa_test_{uuid4().hex}@example.com"

    client.post(
        "/auth/register",
        json={
            "name": "Niharika",
            "email": email,
            "password": "TestPassword123"
        }
    )

    response = client.post(
        "/auth/login",
        json={
            "email": email,
            "password": "TestPassword123"
        }
    )

    assert response.status_code == 200

    return response.json()["access_token"]


def upload_test_pdf(client, headers):
    return client.post(
        "/api/documents/upload",
        headers=headers,
        files={
            "file": (
                "qa_test.pdf",
                b"%PDF-1.4\nTemporary test PDF content",
                "application/pdf"
            )
        }
    )


def test_ask_question_without_token(client):
    response = client.post(
        "/api/documents/3/ask",
        json={
            "question": "What is this document about?",
            "top_k": 3
        }
    )

    assert response.status_code == 401


def test_ask_question_with_empty_question(client):
    token = get_auth_token(client)

    response = client.post(
        "/api/documents/3/ask",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "question": "",
            "top_k": 3
        }
    )

    assert response.status_code == 422


def test_user_can_ask_question_about_own_document(
    client,
    monkeypatch
):
    from app.services import qa_service

    token = get_auth_token(client)
    headers = {"Authorization": f"Bearer {token}"}

    upload_response = upload_test_pdf(client, headers)
    assert upload_response.status_code == 200

    document_id = upload_response.json()["document_id"]

    def fake_retrieve(**kwargs):
        return [
            {
                "text": "This document contains Python information.",
                "metadata": {"chunk_index": 0},
                "distance": 0.1
            }
        ]

    monkeypatch.setattr(
        qa_service,
        "retrieve_relevant_chunks",
        fake_retrieve
    )

    monkeypatch.setattr(
        qa_service,
        "generate_answer",
        lambda **kwargs: "This document contains Python information."
    )

    response = client.post(
        f"/api/documents/{document_id}/ask",
        headers=headers,
        json={
            "question": "What does this document contain?",
            "top_k": 3
        }
    )

    assert response.status_code == 200
    assert "Python" in response.json()["answer"]
    assert "chat_id" in response.json()


def test_user_cannot_ask_question_about_another_users_document(
    client,
    monkeypatch
):
    from app.services import qa_service

    # User A uploads a document
    token_a = get_auth_token(client)
    headers_a = {"Authorization": f"Bearer {token_a}"}

    upload_response = upload_test_pdf(client, headers_a)
    assert upload_response.status_code == 200

    document_id = upload_response.json()["document_id"]

    # User B attempts to access User A's document
    token_b = get_auth_token(client)
    headers_b = {"Authorization": f"Bearer {token_b}"}

    def should_not_retrieve(**kwargs):
        raise AssertionError(
            "Unauthorized request reached ChromaDB retrieval"
        )

    monkeypatch.setattr(
        qa_service,
        "retrieve_relevant_chunks",
        should_not_retrieve
    )

    response = client.post(
        f"/api/documents/{document_id}/ask",
        headers=headers_b,
        json={
            "question": "What is in this document?",
            "top_k": 3
        }
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Document not found"
