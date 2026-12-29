from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.database import Base, get_db
from app.main import app
from app.models import Activity


def test_archiving_record_twice_does_not_duplicate_audit_event():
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
            "entity_type": "applications", "code": "ARCHIVE-ONCE-1", "name": "Archive idempotency"
        }).json()
        first = client.post(f"/api/records/{record['id']}/archive")
        second = client.post(f"/api/records/{record['id']}/archive")
        assert first.status_code == 200
        assert second.status_code == 200
        assert second.json()["already_archived"] is True
        with testing_session() as db:
            events = db.scalars(select(Activity).where(
                Activity.record_id == record["id"], Activity.action == "archived"
            )).all()
            assert len(events) == 1
    finally:
        client.close()
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)
        engine.dispose()
