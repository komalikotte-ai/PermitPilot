from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.database import Base, get_db
from app.main import app


def test_record_list_order_is_stable_for_equal_update_timestamps():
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
        ids = []
        for index in range(3):
            response = client.post("/api/records", json={
                "entity_type": "applications", "code": f"ORDER-{index}",
                "name": f"Order test {index}"
            })
            ids.append(response.json()["id"])
        first = [row["id"] for row in client.get("/api/records").json()]
        second = [row["id"] for row in client.get("/api/records").json()]
        assert first == second
        assert first[:3] == sorted(ids, reverse=True)
    finally:
        client.close()
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)
        engine.dispose()
