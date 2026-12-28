from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.database import Base, get_db
from app.main import app

def setup_client():
    engine=create_engine("sqlite://",connect_args={"check_same_thread":False},poolclass=StaticPool)
    Testing=sessionmaker(bind=engine,autoflush=False,autocommit=False)
    Base.metadata.create_all(engine)
    def override():
        db=Testing()
        try: yield db
        finally: db.close()
    app.dependency_overrides[get_db]=override
    return TestClient(app),engine

def test_health_and_metadata():
    client,engine=setup_client()
    assert client.get("/api/health").json()["status"]=="ok"
    assert "applications" in client.get("/api/meta").json()["entities"]
    client.close(); app.dependency_overrides.clear(); Base.metadata.drop_all(engine)

def test_create_search_update_transition_archive():
    client,engine=setup_client()
    payload={"entity_type":"applications","code":"TEST-100","name":"Test operational record","owner":"Tester","status":"Open","priority":"High"}
    response=client.post("/api/records",json=payload)
    assert response.status_code==201
    row=response.json(); rid=row["id"]
    assert client.get("/api/records",params={"q":"TEST-100"}).json()[0]["id"]==rid
    assert client.patch(f"/api/records/{rid}",json={"priority":"Critical"}).json()["priority"]=="Critical"
    changed=client.post(f"/api/records/{rid}/transition",json={"status":"In Progress","actor":"Tester"})
    assert changed.status_code==200 and changed.json()["status"]=="In Progress"
    assert client.post(f"/api/records/{rid}/archive").json()["success"]
    assert client.get("/api/records",params={"q":"TEST-100"}).json()==[]
    client.close(); app.dependency_overrides.clear(); Base.metadata.drop_all(engine)

def test_duplicate_code_is_rejected():
    client,engine=setup_client()
    payload={"entity_type":"applications","code":"DUP-1","name":"First record"}
    assert client.post("/api/records",json=payload).status_code==201
    assert client.post("/api/records",json=payload).status_code==400
    client.close(); app.dependency_overrides.clear(); Base.metadata.drop_all(engine)

def test_invalid_status_transition_is_rejected():
    client,engine=setup_client()
    row=client.post("/api/records",json={"entity_type":"applications","code":"BAD-1","name":"Bad transition"}).json()
    result=client.post(f"/api/records/{row['id']}/transition",json={"status":"Approved"})
    assert result.status_code==409
    client.close(); app.dependency_overrides.clear(); Base.metadata.drop_all(engine)
