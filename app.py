import os
import subprocess
from flask import Flask, render_template, redirect, url_for, request, flash, jsonify, session
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from flask_bcrypt import Bcrypt
from app.config import config
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'default_dev_key')
# Ensure we have a hash to check against.
# If not in env, we should probably warn, but for now we rely on it.
ADMIN_HASH = os.getenv('ADMIN_PASSWORD_HASH')

bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

class User(UserMixin):
    def __init__(self, id):
        self.id = id

@login_manager.user_loader
def load_user(user_id):
    if user_id == 'admin':
        return User('admin')
    return None

@app.route('/gemini')
def gemini():
    return render_template('gemini.html')

@app.route('/calorie-tracker')
def calorie_tracker():
    return render_template('calorie_tracker.html')

@app.route('/')
@login_required
def index():
    return render_template('portal.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))

    if request.method == 'POST':
        password = request.form.get('password')
        if password and ADMIN_HASH and bcrypt.check_password_hash(ADMIN_HASH, password):
            user = User('admin')
            login_user(user)
            return redirect(url_for('index'))
        else:
            flash('Invalid password', 'error')

    return render_template('login.html')

@app.route('/secure-storage')
@login_required
def dashboard():
    return render_template('dashboard.html', bucket_name=config.BUCKET_NAME)


@app.route('/api/rotate-image', methods=['POST'])
@login_required
def rotate_image():
    from app.storage import rotate_image_in_gcs
    
    data = request.get_json()
    if not data or 'filename' not in data or 'angle' not in data:
        return jsonify({'success': False, 'error': 'Missing filename or angle'}), 400
    
    filename = data['filename']
    try:
        angle = int(data['angle'])
    except ValueError:
        return jsonify({'success': False, 'error': 'Invalid angle'}), 400

    success = rotate_image_in_gcs(filename, angle)
    
    if success:
        return jsonify({'success': True})
    else:
        return jsonify({'success': False, 'error': 'Failed to rotate image'}), 500


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

# ==========================================
#  Ported Backend Logic (formerly in main.py)
# ==========================================

import io
import json
import logging
from datetime import datetime
from google import genai
from google.genai import types
from app.storage import upload_file_to_gcs, download_file_from_gcs, list_files_in_gcs, delete_file_from_gcs

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configure Gemini
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
client = None
if GOOGLE_API_KEY:
    client = genai.Client(api_key=GOOGLE_API_KEY)
else:
    logger.warning("GOOGLE_API_KEY not found in environment variables. AI features will fail.")

@app.route('/upload', methods=['POST'])
@login_required
def upload_file():
    """
    Upload a file to the GCS bucket.
    """
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400

    try:
        logger.info(f"Uploading file: {file.filename}")
        
        # Auto-organize files into folders
        filename = file.filename
        if filename.lower().endswith('.pdf'):
            filename = f"pdf/{filename}"
        elif filename.lower().endswith(('.jpg', '.jpeg')):
            filename = f"jpeg/{filename}"

        # Flask file object doesn't need .file access like FastAPI's UploadFile
        # But we might need to be careful about stream position if it was read before (unlikely here)
        blob_name = upload_file_to_gcs(file, filename, file.content_type)
        return jsonify({"message": "File uploaded successfully", "filename": blob_name})
    except Exception as e:
        logger.error(f"Error uploading file: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/files/<path:filename>', methods=['GET'])
@login_required
def download_file(filename):
    """
    Download or view a file from the GCS bucket.
    """
    try:
        logger.info(f"Downloading file: {filename}")
        content, content_type = download_file_from_gcs(filename)
        if content is None:
            return jsonify({"error": "File not found"}), 404

        from flask import Response
        return Response(content, mimetype=content_type)
    except Exception as e:
        logger.error(f"Error downloading file: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/files', methods=['GET'])
@login_required
def list_files():
    """
    List all files in the GCS bucket.
    """
    try:
        logger.info("Listing files")
        files = list_files_in_gcs()
        return jsonify({"files": files})
    except Exception as e:
        logger.error(f"Error listing files: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/files/<path:filename>', methods=['DELETE'])
@login_required
def delete_file(filename):
    """
    Delete a file from the GCS bucket.
    """
    try:
        logger.info(f"Deleting file: {filename}")
        success = delete_file_from_gcs(filename)
        if not success:
            return jsonify({"error": "File not found"}), 404
        return jsonify({"message": f"File {filename} deleted"})
    except Exception as e:
        logger.error(f"Error deleting file: {e}")
        return jsonify({"error": str(e)}), 500

# --- Calorie Tracker Endpoints ---

@app.route('/log-food', methods=['POST'])
@login_required
def log_food():
    """
    Log a food item to the daily log in GCS.
    Expects JSON: { "name": ..., "calories": ..., "protein": ..., "carbs": ..., "fat": ... }
    """
    try:
        data = request.get_json()
        if not data:
             return jsonify({"error": "Invalid JSON"}), 400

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
            current_log = []

        # 2. Append new item
        log_entry = data.copy()
        if "time" not in log_entry:
             log_entry["time"] = datetime.now().strftime("%I:%M %p")
        
        current_log.append(log_entry)

        # 3. Save back to GCS
        json_bytes = json.dumps(current_log, indent=2).encode('utf-8')
        file_obj = io.BytesIO(json_bytes)
        
        upload_file_to_gcs(file_obj, filename, "application/json")
        
        return jsonify({"message": "Logged successfully", "log": current_log})

    except Exception as e:
        logger.error(f"Error logging food: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/log-food', methods=['GET'])
@login_required
def get_daily_log():
    """
    Get the food log for a specific date (YYYY-MM-DD). Defaults to today.
    """
    try:
        date = request.args.get('date')
        if not date:
            date = datetime.now().strftime("%Y-%m-%d")
            
        filename = f"calories/{date}.json"
        
        content, _ = download_file_from_gcs(filename)
        if not content:
            return jsonify({"items": [], "total_calories": 0})
            
        items = json.loads(content)
        total_calories = sum(item.get("calories", 0) for item in items)
        
        return jsonify({"items": items, "total_calories": total_calories})

    except Exception as e:
        logger.error(f"Error getting log: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/analyze-food', methods=['POST'])
@login_required
def analyze_food():
    """
    Analyze food text using Gemini and return structured calorie data.
    Expects JSON: { "text": "I ate a apple" }
    """
    if not client:
        return jsonify({"error": "GOOGLE_API_KEY is not configured on the server."}), 500

    try:
        data = request.get_json()
        if not data or 'text' not in data:
            return jsonify({"error": "Missing text field"}), 400
            
        user_text = data['text']

        # Use a more robust model configuration
        model = genai.GenerativeModel(
            model_name='gemini-2.5-pro',
            generation_config={"response_mime_type": "application/json"}
        )
        
        prompt = f"""
        You are a nutrition assistant. Analyze the following text and extract the food items.
        
        Text: "{user_text}"
        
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
        
        try:
            result = json.loads(response.text)
            # Handle case where AI returns a list of one object
            if isinstance(result, list) and len(result) > 0:
                result = result[0]
            return jsonify(result)
        except json.JSONDecodeError:
            logger.error(f"Failed to parse JSON from Gemini: {response.text}")
            return jsonify({"error": "Failed to parse AI response."}), 500

    except Exception as e:
        logger.error(f"Error in analyze_food: {e}")
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
