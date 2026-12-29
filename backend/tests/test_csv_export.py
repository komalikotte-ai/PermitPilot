import csv
import io

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app


def test_csv_export_neutralizes_spreadsheet_formulas():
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
        response = client.post(
            "/api/records",
            json={
                "entity_type": "applications",
                "code": "CSV-SEC-1",
                "name": "=HYPERLINK(\"https://example.com\",\"Open\")",
                "description": "  +SUM(1,1)",
            },
        )
        assert response.status_code == 201

        export = client.get("/api/reports/export.csv")
        assert export.status_code == 200
        rows = list(csv.DictReader(io.StringIO(export.text)))

        assert rows[0]["name"] == "'=HYPERLINK(\"https://example.com\",\"Open\")"
        assert rows[0]["description"] == "'  +SUM(1,1)"
    finally:
        client.close()
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)
        engine.dispose()
