from app.main import app
from test_api import setup_client

def test_json_export_shape():
    c,e=setup_client()
    r=c.get("/api/reports/export.json")
    assert r.status_code==200 and r.json()["count"]==len(r.json()["records"])
    c.close(); app.dependency_overrides.clear(); Base.metadata.drop_all(e)
