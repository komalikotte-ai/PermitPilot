from app.main import app
from test_api import setup_client

def test_csv_template_headers():
    c,e=setup_client()
    r=c.get("/api/reports/import-template.csv")
    assert r.status_code==200 and "entity_type,code,name" in r.text
    c.close(); app.dependency_overrides.clear(); Base.metadata.drop_all(e)
