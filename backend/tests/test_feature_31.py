from app.main import app
from test_api import setup_client

def test_entity_type_report():
    c,e=setup_client()
    response=c.get("/api/reports/by-entity-type")
    assert response.status_code==200 and isinstance(response.json(),list)
    c.close(); app.dependency_overrides.clear(); Base.metadata.drop_all(e)
