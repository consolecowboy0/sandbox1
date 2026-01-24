import sys
import os
from unittest.mock import MagicMock

# Define Mock Exception
class MockNotFound(Exception):
    pass

# --- Mocking GCS before app import ---
os.environ["BUCKET_NAME"] = "test-bucket"
mock_storage = MagicMock()
mock_client = MagicMock()
mock_bucket = MagicMock()
mock_blob = MagicMock()

# Mock google.cloud.exceptions
mock_exceptions = MagicMock()
mock_exceptions.NotFound = MockNotFound

# Setup the chain: storage.Client() -> client.bucket() -> bucket.blob()
mock_storage.Client.return_value = mock_client
mock_client.bucket.return_value = mock_bucket
mock_bucket.blob.return_value = mock_blob

# Apply mocks to sys.modules
mock_google_cloud = MagicMock()
sys.modules["google.cloud"] = mock_google_cloud
sys.modules["google.cloud"].storage = mock_storage
sys.modules["google.cloud.storage"] = mock_storage
sys.modules["google.cloud.exceptions"] = mock_exceptions

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def setup_function():
    """Reset mocks before each test."""
    mock_client.reset_mock()
    mock_bucket.reset_mock()
    mock_blob.reset_mock()
    mock_blob.reload.side_effect = None
    mock_blob.delete.side_effect = None

def test_upload_file():
    # Setup
    mock_blob.name = "test_file.txt"

    # Action
    files = {'file': ('test_file.txt', b'test content', 'text/plain')}
    response = client.post("/upload", files=files)

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": "File uploaded successfully", "filename": "test_file.txt"}

    # Verify GCS interactions
    mock_bucket.blob.assert_called_with("test_file.txt")
    # Note: upload_from_file is called on the blob object returned by bucket.blob()
    mock_blob.upload_from_file.assert_called()

def test_list_files():
    # Setup
    mock_blob_item = MagicMock()
    mock_blob_item.name = "file1.txt"
    mock_blob_item.size = 100
    mock_blob_item.content_type = "text/plain"
    mock_blob_item.updated = "2023-01-01"

    mock_bucket.list_blobs.return_value = [mock_blob_item]

    # Action
    response = client.get("/files")

    # Assert
    assert response.status_code == 200
    data = response.json()
    assert len(data["files"]) == 1
    assert data["files"][0]["name"] == "file1.txt"

def test_download_file():
    # Setup
    mock_blob.content_type = "text/plain"

    # Mock open() context manager
    mock_file = MagicMock()
    # Simulate reading chunks
    mock_file.read.side_effect = [b"chunk1", b"chunk2", b""]

    # Mock context manager behavior: with blob.open() as f:
    mock_blob.open.return_value.__enter__.return_value = mock_file
    mock_blob.open.return_value.__exit__.return_value = None

    # Action
    response = client.get("/files/test_file.txt")

    # Assert
    assert response.status_code == 200
    assert response.content == b"chunk1chunk2"
    assert "text/plain" in response.headers["content-type"]
    mock_blob.reload.assert_called()
    mock_blob.open.assert_called_with("rb")

def test_download_file_not_found():
    # Setup
    mock_blob.reload.side_effect = MockNotFound()

    # Action
    response = client.get("/files/missing.txt")

    # Assert
    assert response.status_code == 404

def test_delete_file():
    # Setup
    # No side effect implies success

    # Action
    response = client.delete("/files/test_file.txt")

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": "File test_file.txt deleted"}
    mock_blob.delete.assert_called()

def test_delete_file_not_found():
    # Setup
    mock_blob.delete.side_effect = MockNotFound()

    # Action
    response = client.delete("/files/missing.txt")

    # Assert
    assert response.status_code == 404
