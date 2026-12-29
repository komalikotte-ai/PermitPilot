from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app


def test_comment_rejects_whitespace_only_body():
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
                "code": "COMMENT-VALIDATION-1",
                "name": "Comment validation record",
            },
        )
        assert created.status_code == 201
        record_id = created.json()["id"]

        response = client.post(
            f"/api/records/{record_id}/comments",
            json={"body": "   \n  \t"},
        )
        assert response.status_code == 422
    finally:
        client.close()
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)
        engine.dispose()
