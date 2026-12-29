from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app


def test_record_priority_is_validated_on_create_and_update():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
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
        invalid_create = client.post(
            "/api/records",
            json={"entity_type": "applications", "code": "PRIORITY-BAD-1",
                  "name": "Invalid priority", "priority": "Urgent-ish"},
        )
        assert invalid_create.status_code == 422

        created = client.post(
            "/api/records",
            json={"entity_type": "applications", "code": "PRIORITY-GOOD-1",
                  "name": "Valid priority", "priority": "High"},
        )
        assert created.status_code == 201
        record_id = created.json()["id"]

        invalid_update = client.patch(
            f"/api/records/{record_id}", json={"priority": "Immediate"}
        )
        assert invalid_update.status_code == 422
        assert client.get(f"/api/records/{record_id}").json()["priority"] == "High"
    finally:
        client.close()
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)
        engine.dispose()
