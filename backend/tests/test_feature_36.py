from app.main import app
from test_api import setup_client

def test_delete_comment():
    c,e=setup_client()
    r=c.post("/api/records",json={"entity_type":"applications","code":"DEL-36","name":"Comment parent"}).json()
    cm=c.post(f"/api/records/{r['id']}/comments",json={"body":"Temporary note"}).json()
    assert c.delete(f"/api/records/{r['id']}/comments/{cm['id']}").status_code==200
    assert c.get(f"/api/records/{r['id']}/comments").json()==[]
    c.close(); app.dependency_overrides.clear(); Base.metadata.drop_all(e)
