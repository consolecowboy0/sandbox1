from fastapi import FastAPI, UploadFile, File, HTTPException, Response, Body
from fastapi.middleware.cors import CORSMiddleware
from app.storage import upload_file_to_gcs, download_file_from_gcs, list_files_in_gcs, delete_file_from_gcs
import logging
import os
import json
from google import genai
from google.genai import types
from pydantic import BaseModel
from typing import List, Optional

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="GCS Dropbox API")

# Configure CORS
origins = [
    "http://localhost:5000",
    "http://127.0.0.1:5000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure Gemini
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
client = None
if GOOGLE_API_KEY:
    client = genai.Client(api_key=GOOGLE_API_KEY)
else:
    logger.warning("GOOGLE_API_KEY not found in environment variables. AI features will fail.")

# Data Models
class FoodItem(BaseModel):
    name: str
    calories: int
    protein: Optional[str] = "0g"
    carbs: Optional[str] = "0g"
    fat: Optional[str] = "0g"

class FoodAnalysisRequest(BaseModel):
    text: str

class FoodAnalysisResponse(BaseModel):
    items: List[FoodItem]
    total_calories: int
    summary: str

@app.post("/upload")
def upload_file(file: UploadFile = File(...)):
    """
    Upload a file to the GCS bucket.
    """
    try:
        logger.info(f"Uploading file: {file.filename}")
        # file.file is a SpooledTemporaryFile which behaves like a file object
        # Auto-organize files into folders
        if file.filename.lower().endswith('.pdf'):
            filename = f"pdf/{file.filename}"
        elif file.filename.lower().endswith(('.jpg', '.jpeg')):
            filename = f"jpeg/{file.filename}"
        else:
            filename = file.filename

        filename = upload_file_to_gcs(file.file, filename, file.content_type)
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
def list_files(max_results: int = 50, page_token: Optional[str] = None):
    """
    List files in the GCS bucket with pagination.
    """
    try:
        logger.info(f"Listing files with max_results={max_results}, page_token={page_token}")
        files, next_page_token = list_files_in_gcs(max_results=max_results, page_token=page_token)
        return {"files": files, "next_page_token": next_page_token}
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

import io
from datetime import datetime

# ... imports ...

@app.post("/log-food")
def log_food(item: FoodItem):
    """
    Log a food item to the daily log in GCS.
    """
    try:
        today = datetime.now().strftime("%Y-%m-%d")
        filename = f"calories/{today}.json"
        
        # 1. Try to get existing log
        try:
            content, _ = download_file_from_gcs(filename)
            if content:
                current_log = json.loads(content)
            else:
                current_log = []
        except Exception:
            # If file doesn't exist or error, start fresh
            current_log = []

        # 2. Append new item
        # Add timestamp if not present in item (though frontend sends it mostly for display)
        # We store the structure: {name, calories, protein, carbs, fat, time}
        log_entry = item.dict()
        if "time" not in log_entry:
             log_entry["time"] = datetime.now().strftime("%I:%M %p")
        
        current_log.append(log_entry)

        # 3. Save back to GCS
        json_bytes = json.dumps(current_log, indent=2).encode('utf-8')
        file_obj = io.BytesIO(json_bytes)
        
        upload_file_to_gcs(file_obj, filename, "application/json")
        
        return {"message": "Logged successfully", "log": current_log}

    except Exception as e:
        logger.error(f"Error logging food: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/log-food")
def get_daily_log(date: Optional[str] = None):
    """
    Get the food log for a specific date (YYYY-MM-DD). Defaults to today.
    """
    try:
        if not date:
            date = datetime.now().strftime("%Y-%m-%d")
            
        filename = f"calories/{date}.json"
        
        content, _ = download_file_from_gcs(filename)
        if not content:
            return {"items": [], "total_calories": 0}
            
        items = json.loads(content)
        total_calories = sum(item.get("calories", 0) for item in items)
        
        return {"items": items, "total_calories": total_calories}

    except Exception as e:
        logger.error(f"Error getting log: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/analyze-food", response_model=FoodAnalysisResponse)
def analyze_food(request: FoodAnalysisRequest):
    """
    Analyze food text using Gemini and return structured calorie data.
    """
    if not client:
        raise HTTPException(status_code=500, detail="GOOGLE_API_KEY is not configured on the server.")

    try:
        prompt = f"""
        You are a nutrition assistant. Analyze the following text and extract the food items.
        
        Text: "{request.text}"
        
        Return a JSON object with this schema:
        {{
            "items": [
                {{
                    "name": "Food Name",
                    "calories": integer,
                    "protein": "string (e.g. 10g)",
                    "carbs": "string",
                    "fat": "string"
                }}
            ],
            "total_calories": integer,
            "summary": "Brief summary sentence."
        }}
        """

        response = client.models.generate_content(
            model='gemini-2.0-flash',
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json"
            )
        )
        
        # With response_mime_type="application/json", we don't need markdown stripping usually,
        # but it's safe to keep simple cleaning just in case or just load directly.
        try:
            data = json.loads(response.text)
            return data
        except json.JSONDecodeError:
            logger.error(f"Failed to parse JSON from Gemini: {response.text}")
            raise HTTPException(status_code=500, detail="Failed to parse AI response.")

    except Exception as e:
        logger.error(f"Error in analyze_food: {e}")
        raise HTTPException(status_code=500, detail=str(e))
