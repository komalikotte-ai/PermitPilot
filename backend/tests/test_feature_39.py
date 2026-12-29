from app.main import app
from test_api import setup_client

def test_saved_filter_names_are_case_insensitive():
    c,e=setup_client()
    assert c.post("/api/saved-filters",json={"name":"Unique Name"}).status_code==201
    assert c.post("/api/saved-filters",json={"name":"unique name"}).status_code==400
    c.close(); app.dependency_overrides.clear(); Base.metadata.drop_all(e)
