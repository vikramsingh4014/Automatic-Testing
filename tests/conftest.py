import os
import socket
import threading
import time

import pytest
import uvicorn
from httpx import ASGITransport, AsyncClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


# Force test configuration before importing app modules
os.environ["DATABASE_URL"] = "sqlite:///./test_temp.db"
os.environ["ENV"] = "testing"

from app.database import Base, get_db
from app.kafka_producer import producer as kafka_producer
from app.main import app


# Setup database engine for test suite
engine = create_engine(
    "sqlite:///./test_temp.db",
    connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="function", autouse=True)
def db_session():
    """
    Creates a clean, isolated database for each test.
    Automatically drops and rebuilds all schemas.
    """
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        # Clean up database tables after test
        Base.metadata.drop_all(bind=engine)
        if os.path.exists("./test_temp.db"):
            try:
                os.remove("./test_temp.db")
            except PermissionError:
                pass # Might be locked temporarily by threads

@pytest.fixture(scope="function")
async def client(db_session):
    """
    Returns an async HTTP client for integration/API endpoint testing.
    Overridden to run against the current isolated test db session.
    """
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    app.dependency_overrides[get_db] = override_get_db
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as ac:
        yield ac
    app.dependency_overrides.clear()

@pytest.fixture(scope="function")
def mock_kafka():
    """
    Resets the mocked Kafka event logger for event verification.
    """
    kafka_producer.clear()
    yield kafka_producer
    kafka_producer.clear()

def get_free_port():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(("", 0))
    port = s.getsockname()[1]
    s.close()
    return port

@pytest.fixture(scope="session")
def live_server():
    """
    Launches the target FastAPI application on a background thread.
    Required for Playwright E2E browser UI testing.
    """
    port = get_free_port()
    config = uvicorn.Config(app="app.main:app", port=port, log_level="warning")
    server = uvicorn.Server(config)

    thread = threading.Thread(target=server.run)
    thread.daemon = True
    thread.start()

    # Wait for server to boot
    time.sleep(1.5)

    yield f"http://127.0.0.1:{port}"

    server.should_exit = True
    thread.join(timeout=5)

    # Final cleanup of temp database file if exists
    if os.path.exists("./test_temp.db"):
        try:
            os.remove("./test_temp.db")
        except Exception:
            pass
