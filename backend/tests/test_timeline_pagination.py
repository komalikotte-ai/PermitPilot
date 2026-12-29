from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.database import Base, get_db
from app.main import app


def test_record_timeline_supports_limit_and_offset():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    testing_session = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(engine)

    def override_get_db():
        db = testing_session()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)
    try:
        record = client.post("/api/records", json={
            "entity_type": "applications", "code": "TIMELINE-PAGE-1", "name": "Timeline pagination"
        }).json()
        record_id = record["id"]
        client.patch(f"/api/records/{record_id}", json={"priority": "High"})
        client.patch(f"/api/records/{record_id}", json={"owner": "Reviewer"})
        first = client.get(f"/api/records/{record_id}/timeline", params={"limit": 1, "offset": 0})
        second = client.get(f"/api/records/{record_id}/timeline", params={"limit": 1, "offset": 1})
        assert len(first.json()) == len(second.json()) == 1
        assert first.json()[0]["id"] != second.json()[0]["id"]
        assert client.get(f"/api/records/{record_id}/timeline", params={"offset": -1}).status_code == 422
    finally:
        client.close()
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)
        engine.dispose()
