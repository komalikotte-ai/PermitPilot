import io
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.database import Base, get_db
from app.main import app


def test_csv_import_rejects_missing_or_duplicate_headers():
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
        missing = client.post(
            "/api/reports/import.csv",
            files={"file": ("missing.csv", io.BytesIO(b"code,name\nA-1,Example\n"), "text/csv")},
        )
        duplicate = client.post(
            "/api/reports/import.csv",
            files={"file": ("duplicate.csv", io.BytesIO(
                b"entity_type,code,name,name\napplications,A-1,One,Two\n"
            ), "text/csv")},
        )
        assert missing.status_code == 400
        assert duplicate.status_code == 400
        assert "duplicate" in duplicate.json()["detail"].lower()
    finally:
        client.close()
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)
        engine.dispose()
