from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.database import Base, get_db
from app.main import app


def test_record_codes_and_names_are_trimmed_and_codes_uppercased():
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
        response = client.post("/api/records", json={
            "entity_type": "applications", "code": "  ref-ab12  ", "name": "  Permit review  "
        })
        assert response.status_code == 201
        assert response.json()["code"] == "REF-AB12"
        assert response.json()["name"] == "Permit review"

        duplicate = client.post("/api/records", json={
            "entity_type": "applications", "code": "ref-ab12", "name": "Duplicate reference"
        })
        assert duplicate.status_code == 400
    finally:
        client.close()
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)
        engine.dispose()
