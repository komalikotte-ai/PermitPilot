from app.main import app
from test_api import setup_client

def test_edit_comment():
    c,e=setup_client()
    r=c.post("/api/records",json={"entity_type":"applications","code":"EDIT-37","name":"Comment parent"}).json()
    cm=c.post(f"/api/records/{r['id']}/comments",json={"body":"Before"}).json()
    changed=c.put(f"/api/records/{r['id']}/comments/{cm['id']}",json={"body":"After"})
    assert changed.status_code==200 and changed.json()["body"]=="After"
    c.close(); app.dependency_overrides.clear(); Base.metadata.drop_all(e)
