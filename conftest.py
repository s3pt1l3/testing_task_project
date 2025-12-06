import pytest
from unittest.mock import Mock, patch
from fastapi.testclient import TestClient
from main import app


@pytest.fixture
def mock_redis():
    mock = Mock()
    mock.get.return_value = None
    mock.exists.return_value = False
    mock.set.return_value = True
    mock.delete.return_value = 0
    mock.ping.return_value = True
    return mock


@pytest.fixture
def client(mock_redis):
    with patch('main.redis_client', mock_redis):
        yield TestClient(app)

