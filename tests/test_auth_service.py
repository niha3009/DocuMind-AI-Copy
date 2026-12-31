
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from app.services import auth_service


def test_register_user_success(monkeypatch):

    mock_db = MagicMock()

    # No existing user
    mock_db.query.return_value.filter.return_value.first.return_value = None

    monkeypatch.setattr(
        auth_service,
        "hash_password",
        lambda password: "hashed_test_password"
    )

    result = auth_service.register_user(
        db=mock_db,
        name="Niharika",
        email="niharika@example.com",
        password="TestPassword123"
    )

    assert result.name == "Niharika"
    assert result.email == "niharika@example.com"
    assert result.hashed_password == "hashed_test_password"

    mock_db.add.assert_called_once_with(result)
    mock_db.commit.assert_called_once()
    mock_db.refresh.assert_called_once_with(result)


def test_register_user_existing_email():

    mock_db = MagicMock()

    mock_db.query.return_value.filter.return_value.first.return_value = (
        SimpleNamespace(email="niharika@example.com")
    )

    with pytest.raises(
        ValueError,
        match="Email is already registered"
    ):

        auth_service.register_user(
            db=mock_db,
            name="Niharika",
            email="niharika@example.com",
            password="TestPassword123"
        )

    mock_db.add.assert_not_called()
    mock_db.commit.assert_not_called()


def test_login_user_success(monkeypatch):

    mock_db = MagicMock()

    mock_user = SimpleNamespace(
        id=1,
        name="Niharika",
        email="niharika@example.com",
        hashed_password="hashed_test_password"
    )

    mock_db.query.return_value.filter.return_value.first.return_value = (
        mock_user
    )

    monkeypatch.setattr(
        auth_service,
        "verify_password",
        lambda password, hashed_password: True
    )

    result = auth_service.login_user(
        db=mock_db,
        email="niharika@example.com",
        password="TestPassword123"
    )

    assert result == mock_user


def test_login_user_not_found():

    mock_db = MagicMock()

    mock_db.query.return_value.filter.return_value.first.return_value = None

    with pytest.raises(
        ValueError,
        match="Invalid email or password"
    ):

        auth_service.login_user(
            db=mock_db,
            email="unknown@example.com",
            password="TestPassword123"
        )


def test_login_user_wrong_password(monkeypatch):

    mock_db = MagicMock()

    mock_user = SimpleNamespace(
        id=1,
        name="Niharika",
        email="niharika@example.com",
        hashed_password="hashed_test_password"
    )

    mock_db.query.return_value.filter.return_value.first.return_value = (
        mock_user
    )

    monkeypatch.setattr(
        auth_service,
        "verify_password",
        lambda password, hashed_password: False
    )

    with pytest.raises(
        ValueError,
        match="Invalid email or password"
    ):

        auth_service.login_user(
            db=mock_db,
            email="niharika@example.com",
            password="WrongPassword"
        )
