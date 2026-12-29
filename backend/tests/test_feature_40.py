from app.main import app
from test_api import setup_client

def test_record_search_suggestions():
    c,e=setup_client()
    c.post("/api/records",json={"entity_type":"applications","code":"SUG-40","name":"Suggestion sample"})
    r=c.get("/api/records/suggestions",params={"q":"Sugg"})
    assert r.status_code==200 and r.json()[0]["code"]=="SUG-40"
    c.close(); app.dependency_overrides.clear(); Base.metadata.drop_all(e)
