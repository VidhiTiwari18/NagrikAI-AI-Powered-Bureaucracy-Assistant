import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# Enable test mode BEFORE importing the application.
_previous_testing = os.environ.get("NAGRIKAI_TESTING")
os.environ["NAGRIKAI_TESTING"] = "1"

try:
    from app.database.database import Base, get_db
    from app.main import app
finally:
    if _previous_testing is None:
        os.environ.pop("NAGRIKAI_TESTING", None)
    else:
        os.environ["NAGRIKAI_TESTING"] = _previous_testing


@pytest.fixture
def api_client():
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=test_engine,
    )

    Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as client:
            yield client
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(bind=test_engine)
        test_engine.dispose()
