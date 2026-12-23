import json

import pytest
from fastapi.testclient import TestClient
from app import create_app


@pytest.fixture
def config_file(tmp_path):
    path = tmp_path / "config.json"
    path.write_text(json.dumps({"rooms": ["A", "B"]}),encoding="utf-8",)

    return path


@pytest.fixture
def client(config_file):
    return TestClient(create_app(config_file))
