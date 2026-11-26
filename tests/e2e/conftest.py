import sys
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# Setup path so app can be imported
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
BACKEND_DIR = PROJECT_ROOT / "backend"
FRONTEND_DIR = PROJECT_ROOT / "frontend"

if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.db.session import Base, get_db
from app.main import app

# Isolated In-Memory SQLite Engine for E2E Tests
SQLALCHEMY_DATABASE_URL = "sqlite://"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def db():
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture()
def client(db):
    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def register_and_login(client: TestClient, email: str, password: str = "password123", name: str = "Test User") -> dict:
    """Helper to register and login a user, returning {token, headers, user_id, email, display_name}."""
    resp = client.post("/api/v1/auth/register", json={
        "email": email,
        "password": password,
        "display_name": name,
    })
    user_data = resp.json()
    user_id = user_data.get("id")

    login_resp = client.post("/api/v1/auth/login", data={
        "username": email,
        "password": password,
    })
    token = login_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    return {
        "user_id": user_id,
        "email": email,
        "display_name": name,
        "token": token,
        "headers": headers,
    }


@pytest.fixture()
def user1(client: TestClient) -> dict:
    return register_and_login(client, "user1@example.com", "password123", "User One")


@pytest.fixture()
def user2(client: TestClient) -> dict:
    return register_and_login(client, "user2@example.com", "password123", "User Two")


@pytest.fixture()
def user3(client: TestClient) -> dict:
    return register_and_login(client, "user3@example.com", "password123", "User Three")


@pytest.fixture()
def auth_headers(user1: dict) -> dict:
    return user1["headers"]


@pytest.fixture()
def second_auth_headers(user2: dict) -> dict:
    return user2["headers"]
