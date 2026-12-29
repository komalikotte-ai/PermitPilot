from app.main import app
from test_api import setup_client

def test_31_report():
    c,e=setup_client()
    response=c.get("/api/reports/entity-type-report")
    assert response.status_code==200
    assert isinstance(response.json(),list)
    c.close(); app.dependency_overrides.clear(); Base.metadata.drop_all(e)
