from app.database import Base

def pytest_collection_modifyitems(items):
    # Shared test modules use Base for isolated database cleanup.
    for item in items:
        module = getattr(item, "module", None)
        if module is not None and not hasattr(module, "Base"):
            module.Base = Base
