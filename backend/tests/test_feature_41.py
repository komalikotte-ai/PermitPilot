from app.main import app
from test_api import setup_client

def test_database_diagnostics():
    c,e=setup_client()
    r=c.get("/api/health/database")
    assert r.status_code==200 and r.json()["database"]=="connected"
    c.close(); app.dependency_overrides.clear(); Base.metadata.drop_all(e)
