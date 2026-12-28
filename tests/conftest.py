import os

from dotenv import load_dotenv
from sqlalchemy.engine import make_url

load_dotenv()
target = os.environ["TEST_DATABASE_URL"]
if (
    not make_url(target).database.endswith("_test")
    or make_url(target).database == make_url(os.environ["DATABASE_URL"]).database
):
    raise RuntimeError("Use a dedicated database ending in _test")
os.environ["DATABASE_URL"] = target
import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c
