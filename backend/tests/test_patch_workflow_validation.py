from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app


def test_patch_status_must_follow_allowed_workflow_transition():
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
        created = client.post(
            "/api/records",
            json={
                "entity_type": "applications",
                "code": "PATCH-WORKFLOW-1",
                "name": "Workflow protected record",
                "status": "Open",
            },
        )
        assert created.status_code == 201
        record_id = created.json()["id"]

        invalid = client.patch(
            f"/api/records/{record_id}",
            json={"status": "Approved"},
        )
        assert invalid.status_code == 409
        assert client.get(f"/api/records/{record_id}").json()["status"] == "Open"

        valid = client.patch(
            f"/api/records/{record_id}",
            json={"status": "In Progress"},
        )
        assert valid.status_code == 200
        assert valid.json()["status"] == "In Progress"
    finally:
        client.close()
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)
        engine.dispose()
