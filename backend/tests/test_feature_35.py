from app.main import app
from test_api import setup_client

def test_duplicate_record_creates_open_copy():
    c,e=setup_client()
    r=c.post("/api/records",json={"entity_type":"applications","code":"DUP-35","name":"Source record"}).json()
    copy=c.post(f"/api/records/{r['id']}/duplicate",params={"code":"DUP-35-COPY"})
    assert copy.status_code==201 and copy.json()["status"]=="Open"
    c.close(); app.dependency_overrides.clear(); Base.metadata.drop_all(e)
