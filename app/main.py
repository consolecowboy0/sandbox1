from fastapi import FastAPI, UploadFile, File, HTTPException, Response, Security, Depends, status
from fastapi.security import APIKeyHeader
from app.storage import upload_file_to_gcs, download_file_from_gcs, list_files_in_gcs, delete_file_from_gcs
from app.config import config
import logging
import secrets

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

async def get_api_key(api_key_header: str = Security(api_key_header)):
    if not api_key_header:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing API Key",
        )
    if not secrets.compare_digest(api_key_header, config.API_KEY):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid API Key",
        )
    return api_key_header

app = FastAPI(title="GCS Dropbox API", dependencies=[Depends(get_api_key)])

@app.post("/upload")
def upload_file(file: UploadFile = File(...)):
    """
    Upload a file to the GCS bucket.
    """
    try:
        logger.info(f"Uploading file: {file.filename}")
        # file.file is a SpooledTemporaryFile which behaves like a file object
        filename = upload_file_to_gcs(file.file, file.filename, file.content_type)
        return {"message": "File uploaded successfully", "filename": filename}
    except Exception as e:
        logger.error(f"Error uploading file: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/files/{filename:path}")
def download_file(filename: str):
    """
    Download a file from the GCS bucket.
    """
    try:
        logger.info(f"Downloading file: {filename}")
        content, content_type = download_file_from_gcs(filename)
        if content is None:
            raise HTTPException(status_code=404, detail="File not found")

        return Response(content=content, media_type=content_type)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error downloading file: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/files")
def list_files():
    """
    List all files in the GCS bucket.
    """
    try:
        logger.info("Listing files")
        files = list_files_in_gcs()
        return {"files": files}
    except Exception as e:
        logger.error(f"Error listing files: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/files/{filename:path}")
def delete_file(filename: str):
    """
    Delete a file from the GCS bucket.
    """
    try:
        logger.info(f"Deleting file: {filename}")
        success = delete_file_from_gcs(filename)
        if not success:
            raise HTTPException(status_code=404, detail="File not found")
        return {"message": f"File {filename} deleted"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting file: {e}")
        raise HTTPException(status_code=500, detail=str(e))
