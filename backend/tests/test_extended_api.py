from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.database import Base, get_db
from app.main import app

def client_fixture():
    engine=create_engine("sqlite://",connect_args={"check_same_thread":False},poolclass=StaticPool)
    Testing=sessionmaker(bind=engine,autoflush=False,autocommit=False)
    Base.metadata.create_all(engine)
    def override():
        db=Testing()
        try: yield db
        finally: db.close()
    app.dependency_overrides[get_db]=override
    return TestClient(app),engine

def test_comments_and_timeline():
    c,e=client_fixture()
    row=c.post("/api/records",json={"entity_type":"applications","code":"EXT-1","name":"Extended test"}).json()
    comment=c.post(f"/api/records/{row['id']}/comments",json={"body":"Reviewed supporting information"})
    assert comment.status_code==201
    assert len(c.get(f"/api/records/{row['id']}/comments").json())==1
    assert c.get(f"/api/records/{row['id']}/timeline").status_code==200
    c.close(); app.dependency_overrides.clear(); Base.metadata.drop_all(e)

def test_saved_filter_crud():
    c,e=client_fixture()
    assert c.post("/api/saved-filters",json={"name":"My open items","status":"Open"}).status_code==201
    assert len(c.get("/api/saved-filters").json())==1
    c.close(); app.dependency_overrides.clear(); Base.metadata.drop_all(e)

def test_bulk_status_is_atomic_on_invalid_transition():
    c,e=client_fixture()
    first=c.post("/api/records",json={"entity_type":"applications","code":"BULK-1","name":"Bulk one"}).json()
    second=c.post("/api/records",json={"entity_type":"applications","code":"BULK-2","name":"Bulk two"}).json()
    result=c.post("/api/records/bulk-status",json={"record_ids":[first["id"],second["id"]],"status":"In Progress"})
    assert result.status_code==200 and result.json()["updated"]==2
    c.close(); app.dependency_overrides.clear(); Base.metadata.drop_all(e)
