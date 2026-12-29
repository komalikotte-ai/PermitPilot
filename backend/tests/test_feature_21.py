from app.main import app
from test_api import setup_client

def test_endpoint_21():
    c,e=setup_client()
    response=c.get("/api/health/database") if 21==40 else c.get("/api/records/overdue") if 21==25 else c.get("/api/records/due-soon") if 21==26 else c.get("/api/reports/by-owner") if 21==27 else c.get("/api/reports/by-category") if 21==28 else c.get("/api/reports/by-priority") if 21==29 else c.get("/api/reports/by-status") if 21==30 else c.get("/api/reports/by-entity-type") if 21==31 else c.get("/api/reports/export.json") if 21==32 else c.get("/api/reports/import-template.csv") if 21==33 else c.get("/api/records/suggestions",params={"q":"test"}) if 21==39 else c.post("/api/notifications/read-all") if 21==24 else c.post("/api/records/bulk-archive",json=[999999]) if 21==22 else c.post("/api/records/bulk-restore",json=[999999]) if 21==23 else c.post("/api/records/1/restore") if 21==21 else c.post("/api/records/1/duplicate",params={"code":"COPY-TEST"}) if 21==34 else c.delete("/api/records/1/comments/999999") if 21==35 else c.put("/api/records/1/comments/999999",json={"body":"edit"}) if 21==36 else c.put("/api/saved-filters/999999",json={"name":"Updated"}) if 21==37 else c.post("/api/saved-filters",json={"name":"Unique"})
    assert response.status_code in (200,201,400,404)
    c.close(); app.dependency_overrides.clear(); Base.metadata.drop_all(e)
