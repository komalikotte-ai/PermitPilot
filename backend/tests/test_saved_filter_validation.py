from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.database import Base, get_db
from app.main import app


def test_saved_filter_rejects_unknown_entity_type_and_status():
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
        assert client.post("/api/saved-filters", json={
            "name": "Unknown type", "entity_type": "widgets"
        }).status_code == 422
        assert client.post("/api/saved-filters", json={
            "name": "Unknown status", "status": "Finished-ish"
        }).status_code == 422
        valid = client.post("/api/saved-filters", json={
            "name": "Open applications", "entity_type": "applications", "status": "Open"
        })
        assert valid.status_code == 201
    finally:
        client.close()
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)
        engine.dispose()
