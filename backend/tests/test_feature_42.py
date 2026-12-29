from app.main import app
from test_api import setup_client

def test_unread_notification_count():
    c,e=setup_client()
    r=c.get("/api/notifications/unread-count")
    assert r.status_code==200 and isinstance(r.json()["unread"],int)
    c.close(); app.dependency_overrides.clear(); Base.metadata.drop_all(e)
