from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.database import Base, get_db
from app.main import app


def test_activity_feed_supports_limit_and_offset():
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
        for index in range(3):
            response = client.post("/api/records", json={
                "entity_type": "applications", "code": f"ACT-PAGE-{index}",
                "name": f"Activity page record {index}"
            })
            assert response.status_code == 201
        first_page = client.get("/api/activity", params={"limit": 2, "offset": 0})
        second_page = client.get("/api/activity", params={"limit": 2, "offset": 2})
        assert first_page.status_code == second_page.status_code == 200
        assert len(first_page.json()) == 2
        assert len(second_page.json()) == 1
        assert first_page.json()[0]["id"] != second_page.json()[0]["id"]
        assert client.get("/api/activity", params={"offset": -1}).status_code == 422
    finally:
        client.close()
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)
        engine.dispose()
