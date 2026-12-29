import io
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.database import Base, get_db
from app.main import app
from app.models import Record


def test_csv_import_rejects_more_than_one_thousand_rows_without_partial_import():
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
        lines = ["entity_type,code,name"]
        lines.extend(f"applications,CSV-LIMIT-{i},Record {i}" for i in range(1001))
        payload = "\n".join(lines).encode()
        response = client.post(
            "/api/reports/import.csv",
            files={"file": ("records.csv", io.BytesIO(payload), "text/csv")},
        )
        assert response.status_code == 413
        with testing_session() as db:
            assert db.scalar(select(Record.id).where(Record.code == "CSV-LIMIT-0")) is None
    finally:
        client.close()
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)
        engine.dispose()
