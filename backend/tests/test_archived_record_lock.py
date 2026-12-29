from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.database import Base, get_db
from app.main import app


def test_archived_records_cannot_be_edited_or_transitioned():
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
            "entity_type": "applications", "code": "ARCHIVE-LOCK-1", "name": "Archived record"
        }).json()
        record_id = record["id"]
        assert client.post(f"/api/records/{record_id}/archive").status_code == 200
        assert client.patch(f"/api/records/{record_id}", json={"name": "Changed"}).status_code == 409
        assert client.post(f"/api/records/{record_id}/transition",
                           json={"status": "In Progress"}).status_code == 409
        assert client.get(f"/api/records/{record_id}").json()["name"] == "Archived record"
    finally:
        client.close()
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)
        engine.dispose()
