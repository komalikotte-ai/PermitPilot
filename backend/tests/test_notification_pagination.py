from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.database import Base, get_db
from app.main import app
from app.models import Notification


def test_notification_inbox_supports_limit_and_offset():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    testing_session = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(engine)
    with testing_session() as db:
        db.add_all([Notification(title=f"Notice {i}", message=f"Message {i}") for i in range(3)])
        db.commit()

    def override_get_db():
        db = testing_session()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)
    try:
        first = client.get("/api/notifications", params={"limit": 2, "offset": 0})
        second = client.get("/api/notifications", params={"limit": 2, "offset": 2})
        assert first.status_code == second.status_code == 200
        assert len(first.json()) == 2
        assert len(second.json()) == 1
        assert client.get("/api/notifications", params={"offset": -1}).status_code == 422
    finally:
        client.close()
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)
        engine.dispose()
