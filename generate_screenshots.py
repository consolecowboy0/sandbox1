import os
import sys
import threading
import time
import importlib.util
from unittest.mock import MagicMock
from playwright.sync_api import sync_playwright

# 1. Setup Environment
os.environ['BUCKET_NAME'] = 'dummy-bucket'
os.environ['SECRET_KEY'] = 'test-secret'
os.environ['ADMIN_PASSWORD_HASH'] = 'dummy-hash'
os.environ['OAUTHLIB_INSECURE_TRANSPORT'] = '1'

# 2. Mock dependencies
sys.modules['google.cloud'] = MagicMock()
sys.modules['google.cloud.storage'] = MagicMock()
sys.modules['google.generativeai'] = MagicMock()

# 3. Load app.py specifically (bypassing 'app' package)
spec = importlib.util.spec_from_file_location("flask_app", "app.py")
flask_app = importlib.util.module_from_spec(spec)
sys.modules["flask_app"] = flask_app
spec.loader.exec_module(flask_app)

# 4. Patch application logic
# Patch functions in the loaded flask_app module
flask_app.list_files_in_gcs = MagicMock(return_value=[
    {'name': 'project_proposal.pdf', 'size': 10240, 'content_type': 'application/pdf', 'updated': '2023-10-27 10:00:00'},
    {'name': 'vacation.jpg', 'size': 204800, 'content_type': 'image/jpeg', 'updated': '2023-10-26 15:30:00'},
    {'name': 'notes.txt', 'size': 120, 'content_type': 'text/plain', 'updated': '2023-10-25 09:15:00'}
])

def mock_download(filename):
    if 'calories' in filename:
        json_data = '''[
            {"name": "Oatmeal", "calories": 150, "protein": "5g", "carbs": "27g", "fat": "3g", "time": "08:00 AM"},
            {"name": "Banana", "calories": 105, "protein": "1.3g", "carbs": "27g", "fat": "0.3g", "time": "08:05 AM"},
            {"name": "Grilled Chicken Salad", "calories": 450, "protein": "40g", "carbs": "12g", "fat": "20g", "time": "12:30 PM"}
        ]'''
        return json_data.encode('utf-8'), 'application/json'
    return b'fake content', 'text/plain'

flask_app.download_file_from_gcs = MagicMock(side_effect=mock_download)

# Patch bcrypt to always accept password
flask_app.bcrypt.check_password_hash = MagicMock(return_value=True)

# 5. Run Flask App in Thread
def run_flask():
    flask_app.app.run(port=5001, use_reloader=False)

server_thread = threading.Thread(target=run_flask)
server_thread.daemon = True
server_thread.start()

time.sleep(2)

BASE_URL = "http://localhost:5001"
OUTPUT_DIR = "screenshots"

if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

# 6. Capture Screenshots
with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={'width': 1280, 'height': 720})

    print("Navigating to Login...")
    page.goto(f"{BASE_URL}/login")
    page.screenshot(path=f"{OUTPUT_DIR}/1_login.png")

    print("Logging in...")
    page.fill("input[name='password']", "password")
    page.keyboard.press("Enter")
    page.wait_for_url(f"{BASE_URL}/")

    print("Navigating to Portal...")
    page.screenshot(path=f"{OUTPUT_DIR}/2_portal.png")

    print("Navigating to Gemini...")
    page.goto(f"{BASE_URL}/gemini")
    page.screenshot(path=f"{OUTPUT_DIR}/3_gemini.png")

    print("Navigating to Calorie Tracker...")
    page.goto(f"{BASE_URL}/calorie-tracker")
    time.sleep(1)
    page.screenshot(path=f"{OUTPUT_DIR}/4_calorie_tracker.png")

    print("Navigating to Secure Storage...")
    page.goto(f"{BASE_URL}/secure-storage")
    time.sleep(1)
    page.screenshot(path=f"{OUTPUT_DIR}/5_secure_storage.png")

    browser.close()
    print("Done!")
