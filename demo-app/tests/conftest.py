import pytest
from fastapi.testclient import TestClient

from demo_app.main import create_app

# Invented values: no test needs a real Chatwoot or a real key.
SETTINGS = {
    "CHATWOOT_URL": "http://helpdesk.example:3000",
    "CHATWOOT_WEBSITE_TOKEN": "website-token-1",
    "CHATWOOT_IDENTITY_SECRET": "s3cret-identity",
}


@pytest.fixture
def client() -> TestClient:
    return TestClient(create_app(SETTINGS))
