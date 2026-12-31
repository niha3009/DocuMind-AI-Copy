
import pytest

from app.main import app
from app.core.database import get_db
from tests.test_database import get_test_db, test_engine
from app.core.database import Base

from fastapi.testclient import TestClient


@pytest.fixture(scope="session", autouse=True)
def create_test_tables():
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture
def client():
    app.dependency_overrides[get_db] = get_test_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
