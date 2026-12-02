import os

# Must be set before config is imported; overrides .env and CI values.
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["TEST_ENV"] = "true"
os.environ["SECRET_KEY"] = "test"

import pytest  # noqa: E402

from app import app  # noqa: E402
from db_helper import setup_db  # noqa: E402


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.app_context():
        setup_db()
        with app.test_client() as test_client:
            yield test_client
