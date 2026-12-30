
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.database import DATABASE_URL

TEST_DATABASE_URL = DATABASE_URL.set(database="documind_test")

test_engine = create_engine(
    TEST_DATABASE_URL,
    pool_pre_ping=True
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine
)


def get_test_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
