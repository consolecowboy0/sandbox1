import os
import signal
import sys
import subprocess
import time
from dotenv import load_dotenv

def check_environment():
    """Checks for necessary environment variables."""
    # Load .env file
    load_dotenv()
    
    bucket_name = os.getenv("BUCKET_NAME")
    if not bucket_name:
        print("\033[91m[ERROR] BUCKET_NAME is not set in the environment or .env file.\033[0m")
        print("Please set BUCKET_NAME to your Google Cloud Storage bucket name.")
        return False

    # Auto-detect accessible credentials file
    potential_creds = ["credentials.json", "service_account.json"]
    found_creds = None
    
    # Check if GOOGLE_APPLICATION_CREDENTIALS is already set
    if os.getenv("GOOGLE_APPLICATION_CREDENTIALS"):
        found_creds = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    else:
        # Check local files
        for f in potential_creds:
            if os.path.exists(f):
                found_creds = os.path.abspath(f)
                os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = found_creds
                break

    if not found_creds:
        print("\033[93m[INFO] No credentials file found. Using Application Default Credentials (ADC).\033[0m")
        print("\033[90mTip: You can place a 'credentials.json' file in this folder to use specific service account keys.\033[0m")
    else:
        if not os.path.exists(found_creds):
             print(f"\033[91m[ERROR] GOOGLE_APPLICATION_CREDENTIALS file not found at: {found_creds}\033[0m")
             return False
        print(f"\033[92m[INFO] Using credentials from: {found_creds}\033[0m")

    return True

def start_services():
    """Starts the Flask and FastAPI services."""
    processes = []
    
    try:
        # Start FastAPI backend (Uvicorn)
        print("\033[94m[BOOT] Starting FastAPI backend on port 8000...\033[0m")
        fastapi_proc = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"],
            cwd=os.path.dirname(os.path.abspath(__file__))
        )
        processes.append(fastapi_proc)
        
        # Give Uvicorn a moment to start
        time.sleep(2)
        
        # Start Flask frontend
        print("\033[94m[BOOT] Starting Flask frontend on port 5000...\033[0m")
        flask_proc = subprocess.Popen(
            [sys.executable, "app.py"],
            cwd=os.path.dirname(os.path.abspath(__file__)),
            env={**os.environ, "FLASK_ENV": "development"} # Ensure debug mode if needed, though app.py has run(debug=True)
        )
        processes.append(flask_proc)
        
        print("\033[92m[BOOT] All services started. Press Ctrl+C to stop.\033[0m")
        print("Frontend: http://localhost:5000")
        print("Backend:  http://localhost:8000/docs")
        
        # Monitor processes
        while True:
            for p in processes:
                if p.poll() is not None:
                    print(f"\033[91m[ERROR] A process (PID {p.pid}) has exited unexpectedly.\033[0m")
                    return
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n\033[93m[BOOT] Shutting down services...\033[0m")
    finally:
        for p in processes:
            if p.poll() is None:
                p.terminate()
                try:
                    p.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    p.kill()
        print("\033[92m[BOOT] Shutdown complete.\033[0m")

if __name__ == "__main__":
    if check_environment():
        start_services()
    else:
        sys.exit(1)
