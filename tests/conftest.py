import os
import sys

import pytest
from fastapi.testclient import TestClient


# Ensure project root on sys.path so `import app` works when running pytest
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app.main import create_app  # noqa: E402
from app.services.tasks import task_service  # noqa: E402
from app.services.users import user_service  # noqa: E402


@pytest.fixture()
def client():
    # reset in-memory stores between tests
    task_service.reset()
    user_service.reset()
    app = create_app()
    return TestClient(app)
