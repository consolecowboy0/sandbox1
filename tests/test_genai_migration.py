import sys
import os
import json
import pytest
from unittest.mock import MagicMock, patch

# --- Mock GCS ---
# Must be done before imports
mock_storage = MagicMock()
mock_client = MagicMock()
mock_bucket = MagicMock()
mock_blob = MagicMock()
mock_storage.Client.return_value = mock_client
mock_client.bucket.return_value = mock_bucket
mock_bucket.blob.return_value = mock_blob

mock_google_cloud = MagicMock()
mock_google_cloud.storage = mock_storage
sys.modules["google.cloud"] = mock_google_cloud
sys.modules["google.cloud.storage"] = mock_storage

# --- Tests ---

@pytest.fixture
def mock_genai_client():
    with patch("google.genai.Client") as MockClient:
        mock_instance = MagicMock()
        MockClient.return_value = mock_instance
        yield mock_instance

def import_root_app():
    import importlib.util
    # Assuming app.py is in the current directory (repo root)
    spec = importlib.util.spec_from_file_location("root_app", os.path.abspath("app.py"))
    root_app = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(root_app)
    return root_app

def test_flask_app_gemini(mock_genai_client):
    os.environ["GOOGLE_API_KEY"] = "fake-key"
    os.environ["SECRET_KEY"] = "test"
    os.environ["ADMIN_PASSWORD_HASH"] = "$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWrn96pzwLOx/u0y.F0y.F0y.F0y."
    os.environ["BUCKET_NAME"] = "test-bucket"

    # Import root app
    # We must ensure app.config is reloaded or OK
    # app.py imports app.config.config.
    # If app.config was already imported, we might need to reload it.
    import app.config
    import importlib
    importlib.reload(app.config)

    root_app = import_root_app()

    # Setup mock response
    mock_response = MagicMock()
    mock_response.text = json.dumps({
        "items": [{"name": "Apple", "calories": 95}],
        "total_calories": 95,
        "summary": "One apple."
    })
    mock_genai_client.models.generate_content.return_value = mock_response

    test_client = root_app.app.test_client()

    # Login simulation
    with test_client.session_transaction() as sess:
        sess['_user_id'] = 'admin'

    # Call Endpoint
    response = test_client.post("/analyze-food", json={"text": "Apple"})

    # Assertions
    assert response.status_code == 200
    assert response.json["total_calories"] == 95

    # Verify the new SDK method was called
    mock_genai_client.models.generate_content.assert_called()
    _, kwargs = mock_genai_client.models.generate_content.call_args

    # Check arguments verify correct migration
    assert kwargs.get("model") == "gemini-2.0-flash"

def test_fastapi_app_gemini(mock_genai_client):
    os.environ["GOOGLE_API_KEY"] = "fake-key"
    os.environ["BUCKET_NAME"] = "test-bucket"

    import app.config
    import importlib
    importlib.reload(app.config)

    from app import main
    importlib.reload(main)

    mock_response = MagicMock()
    mock_response.text = json.dumps({
        "items": [{"name": "Banana", "calories": 105}],
        "total_calories": 105,
        "summary": "One banana."
    })
    mock_genai_client.models.generate_content.return_value = mock_response

    from fastapi.testclient import TestClient
    client = TestClient(main.app)

    response = client.post("/analyze-food", json={"text": "Banana"})

    assert response.status_code == 200
    assert response.json()["total_calories"] == 105

    # Verify the new SDK method was called
    mock_genai_client.models.generate_content.assert_called()
    _, kwargs = mock_genai_client.models.generate_content.call_args
    assert kwargs.get("model") == "gemini-2.0-flash"
