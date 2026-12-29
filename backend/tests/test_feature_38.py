from app.main import app
from test_api import setup_client

def test_update_saved_filter():
    c,e=setup_client()
    r=c.post("/api/saved-filters",json={"name":"Old filter","status":"Open"}).json()
    changed=c.put(f"/api/saved-filters/{r['id']}",json={"name":"New filter","status":"In Review"})
    assert changed.status_code==200 and changed.json()["status"]=="In Review"
    c.close(); app.dependency_overrides.clear(); Base.metadata.drop_all(e)
