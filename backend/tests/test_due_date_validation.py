from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app


def test_record_create_and_update_reject_invalid_due_dates():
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
            json={"entity_type": "applications", "code": "DATE-BAD-1",
                  "name": "Invalid date", "due_date": "31-12-2026"},
        )
        assert invalid_create.status_code == 422

        created = client.post(
            "/api/records",
            json={"entity_type": "applications", "code": "DATE-GOOD-1",
                  "name": "Valid date", "due_date": "2026-12-31"},
        )
        assert created.status_code == 201
        record_id = created.json()["id"]

        invalid_update = client.patch(
            f"/api/records/{record_id}", json={"due_date": "not-a-date"}
        )
        assert invalid_update.status_code == 422
        assert client.get(f"/api/records/{record_id}").json()["due_date"] == "2026-12-31"
    finally:
        client.close()
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)
        engine.dispose()
