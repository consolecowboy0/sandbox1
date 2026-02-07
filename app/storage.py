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

    files = [{
        "name": blob.name,
        "size": blob.size,
        "content_type": blob.content_type,
        "updated": blob.updated
    } for blob in blobs]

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

def rotate_image_in_gcs(filename, angle):
    """
    Rotates an image in GCS by the specified angle.

    Args:
        filename: The name of the file to rotate.
        angle: The angle to rotate (positive for CCW/left, negative for CW/right... wait, PIL rotate is CCW).
               Let's clarify: user wants "Right" (CW) and "Left" (CCW).
               PIL's rotate() method rotates counter-clockwise.
               So -90 is 90 degrees Clockwise (Right).
               90 is 90 degrees Counter-Clockwise (Left).

    Returns:
        True if successful, False if failed.
    """
    from PIL import Image
    import io

    bucket = get_bucket()
    blob = bucket.blob(filename)

    if not blob.exists():
        logging.error(f"Image {filename} not found.")
        return False

    try:
        # Download as bytes
        image_bytes = blob.download_as_bytes()
        
        # Open with Pillow
        image = Image.open(io.BytesIO(image_bytes))
        
        # Rotate
        # expand=True changes size if needed (e.g. rectangular img)
        rotated_image = image.rotate(angle, expand=True)

        # Save back to bytes
        output_buffer = io.BytesIO()
        # Preserve format, default to JPEG if unknown
        fmt = image.format if image.format else 'JPEG'
        rotated_image.save(output_buffer, format=fmt)
        output_buffer.seek(0)

        # Upload back to GCS
        # We can reuse the content type from the original blob, or let custom metadata handle it
        # Ideally preserve content type
        blob.upload_from_file(output_buffer, content_type=blob.content_type)
        
        logging.info(f"Rotated image {filename} by {angle} degrees.")
        return True

    except Exception as e:
        logging.error(f"Error rotating image {filename}: {e}")
        return False
