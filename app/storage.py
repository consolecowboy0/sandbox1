from google.cloud import storage
from app.config import config
import logging

# Initialize the GCS client
# We assume ADC (Application Default Credentials) are set up in the environment
storage_client = storage.Client()
bucket_name = config.BUCKET_NAME

def get_bucket():
    """Retrieve the bucket object."""
    return storage_client.bucket(bucket_name)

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

    logging.info(f"File {filename} uploaded to {bucket_name}.")
    return blob.name

def download_file_from_gcs(filename):
    """
    Downloads a file from GCS as a stream.

    Args:
        filename: The name of the file to download.

    Returns:
        A tuple containing (file stream generator, content_type).
        Returns (None, None) if file not found.
    """
    bucket = get_bucket()
    blob = bucket.get_blob(filename)

    if not blob:
        return None, None

    def stream_file():
        # Use larger chunks (1MB) to reduce thread context switching overhead
        # as Starlette runs sync generators in a threadpool.
        chunk_size = 1024 * 1024
        with blob.open("rb") as f:
            while chunk := f.read(chunk_size):
                yield chunk

    return stream_file(), blob.content_type

def list_files_in_gcs():
    """
    Lists files in the GCS bucket.

    Returns:
        A list of dictionaries containing file metadata.
    """
    bucket = get_bucket()
    blobs = bucket.list_blobs()

    files = []
    for blob in blobs:
        files.append({
            "name": blob.name,
            "size": blob.size,
            "content_type": blob.content_type,
            "updated": blob.updated
        })

    return files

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
    logging.info(f"File {filename} deleted from {bucket_name}.")
    return True
