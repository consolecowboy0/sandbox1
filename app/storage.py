from google.cloud import storage
from app.config import config
import logging

# Initialize the GCS client
# We assume ADC (Application Default Credentials) are set up in the environment
storage_client = None

def get_storage_client():
    global storage_client
    if storage_client is None:
        storage_client = storage.Client()
    return storage_client

def get_bucket():
    """Retrieve the bucket object."""
    client = get_storage_client()
    return client.bucket(config.BUCKET_NAME)

def upload_file_to_gcs(file_obj, filename, content_type):
    """
    Uploads a file-like object to GCS.

    Args:
        file_obj: A file-like object (bytes) to upload.
        filename: The destination filename in the bucket.
        content_type: The content type of the file.

    Returns:
        The public URL of the uploaded file (if applicable) or the blob name.
    """
    bucket = get_bucket()
    blob = bucket.blob(filename)

    # Reset file pointer just in case
    file_obj.seek(0)

    blob.upload_from_file(file_obj, content_type=content_type)

    logging.info(f"File {filename} uploaded to {config.BUCKET_NAME}.")
    return blob.name

def download_file_from_gcs(filename):
    """
    Downloads a file from GCS as bytes.

    Args:
        filename: The name of the file to download.

    Returns:
        A tuple containing (file content as bytes, content_type).
        Returns (None, None) if file not found.
    """
    bucket = get_bucket()
    blob = bucket.blob(filename)

    if not blob.exists():
        return None, None

    blob.reload() # Fetch metadata
    return blob.download_as_bytes(), blob.content_type

def list_files_in_gcs(max_results=50, page_token=None):
    """
    Lists files in the GCS bucket with pagination.

    Args:
        max_results (int): Maximum number of files to return.
        page_token (str): Token for the page to retrieve.

    Returns:
        tuple: (list of file metadata dicts, next_page_token string or None)
    """
    bucket = get_bucket()
    blobs = bucket.list_blobs(max_results=max_results, page_token=page_token, page_size=max_results)

    files = []
    for blob in blobs:
        files.append({
            "name": blob.name,
            "size": blob.size,
            "content_type": blob.content_type,
            "updated": blob.updated
        })

    return files, blobs.next_page_token

def delete_file_from_gcs(filename):
    """
    Deletes a file from GCS.

    Args:
        filename: The name of the file to delete.

    Returns:
        True if deleted, False if not found.
    """
    bucket = get_bucket()
    blob = bucket.blob(filename)

    if not blob.exists():
        return False

    blob.delete()
    logging.info(f"File {filename} deleted from {config.BUCKET_NAME}.")
    return True
