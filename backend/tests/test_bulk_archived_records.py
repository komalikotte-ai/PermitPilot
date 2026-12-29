from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.database import Base, get_db
from app.main import app


def test_bulk_status_rejects_archived_records_without_partial_updates():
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
        records = []
        for index in range(2):
            records.append(client.post("/api/records", json={
                "entity_type": "applications", "code": f"BULK-ARCH-{index}",
                "name": f"Bulk archive {index}"
            }).json())
        assert client.post(f"/api/records/{records[1]['id']}/archive").status_code == 200
        result = client.post("/api/records/bulk-status", json={
            "record_ids": [records[0]["id"], records[1]["id"]], "status": "In Progress"
        })
        assert result.status_code == 409
        assert client.get(f"/api/records/{records[0]['id']}").json()["status"] == "Open"
    finally:
        client.close()
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)
        engine.dispose()
