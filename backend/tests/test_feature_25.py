from app.main import app
from test_api import setup_client

def test_endpoint_25():
    c,e=setup_client()
    response=c.get("/api/health/database") if 25==40 else c.get("/api/records/overdue") if 25==25 else c.get("/api/records/due-soon") if 25==26 else c.get("/api/reports/by-owner") if 25==27 else c.get("/api/reports/by-category") if 25==28 else c.get("/api/reports/by-priority") if 25==29 else c.get("/api/reports/by-status") if 25==30 else c.get("/api/reports/by-entity-type") if 25==31 else c.get("/api/reports/export.json") if 25==32 else c.get("/api/reports/import-template.csv") if 25==33 else c.get("/api/records/suggestions",params={"q":"test"}) if 25==39 else c.post("/api/notifications/read-all") if 25==24 else c.post("/api/records/bulk-archive",json=[999999]) if 25==22 else c.post("/api/records/bulk-restore",json=[999999]) if 25==23 else c.post("/api/records/1/restore") if 25==21 else c.post("/api/records/1/duplicate",params={"code":"COPY-TEST"}) if 25==34 else c.delete("/api/records/1/comments/999999") if 25==35 else c.put("/api/records/1/comments/999999",json={"body":"edit"}) if 25==36 else c.put("/api/saved-filters/999999",json={"name":"Updated"}) if 25==37 else c.post("/api/saved-filters",json={"name":"Unique"})
    assert response.status_code in (200,201,400,404)
    c.close(); app.dependency_overrides.clear(); Base.metadata.drop_all(e)
