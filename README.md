# Personal Cloud Dashboard & Storage API

A dual-component project featuring a secure Personal Dashboard (Flask) and a Dropbox-like Storage API (FastAPI) backed by Google Cloud Storage (GCS), along with Terraform infrastructure code.

## Project Architecture

The project consists of three main parts:
1.  **Dashboard (`app.py`)**: A Flask web application providing a secure, password-protected UI with widgets for Files, System Status, Notes, and Analytics.
2.  **Storage API (`app/`)**: A FastAPI backend that handles file uploads, downloads, and listing from a Google Cloud Storage bucket.
3.  **Infrastructure (`infra/`)**: Terraform configuration to provision the necessary GCS bucket.

## Prerequisites

*   Python 3.8+
*   Google Cloud Platform (GCP) Account
*   [Google Cloud SDK](https://cloud.google.com/sdk/docs/install) (for authentication)
*   [Terraform](https://developer.hashicorp.com/terraform/downloads) (optional, for infrastructure provisioning)

## Installation & Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Infrastructure Setup (Optional)
If you don't already have a GCS bucket, you can use the included Terraform code to create one.
```bash
cd infra
cp terraform.tfvars.example terraform.tfvars
# Edit terraform.tfvars to set your project_id and desired bucket_name
terraform init
terraform apply
```

### 3. Environment Configuration
Create a `.env` file in the root directory:
```bash
cp .env.example .env
```
Edit `.env` with the following variables:
*   `SECRET_KEY`: A random string for Flask session security.
*   `BUCKET_NAME`: The name of your GCS bucket (from step 2).
*   `ADMIN_PASSWORD_HASH`: The bcrypt hash of your dashboard password.

### 4. Password Setup
To key your dashboard password, run the helper script:
```bash
python generate_hash.py
# Edit the script if you want to change the default password from "secure_password"
```
Copy the outputted hash into your `.env` file as `ADMIN_PASSWORD_HASH`.

### 5. Google Cloud Authentication
You have two options for authentication:

**Option A: Simple Setup (Service Account Key)** - *Recommended for beginners*
1.  Go to the [Google Cloud Console > IAM & Admin > Service Accounts](https://console.cloud.google.com/iam-admin/serviceaccounts).
2.  Select your project.
3.  Click on an existing service account (or create one) that has `Storage Object Admin` permissions.
4.  Go to the **Keys** tab -> **Add Key** -> **Create new key** -> **JSON**.
5.  A file will download to your computer.
6.  Rename this file to `credentials.json` and move it into this project's root folder (same folder as `boot.py`).
7.  The app will automatically find and use it!

**Option B: Advanced Setup (gcloud CLI)**
If you have the Google Cloud SDK installed, you can authenticate your machine directly involving no files:
```bash
gcloud auth application-default login
```

---

## Usage

### Quick Start (Recommended)
You can start both the Dashboard (Flask) and Storage API (FastAPI) concurrently using the `boot.py` script:
```bash
python boot.py
```
This script checks your environment and launches both services.
*   **Front End**: [http://localhost:5000](http://localhost:5000)
*   **Back End**: [http://localhost:8000/docs](http://localhost:8000/docs)

### Manual Start
Alternatively, you can run each service individually:

#### Running the Dashboard (Frontend)
The dashboard provides the user interface.
```bash
python app.py
```
*   **URL**: [http://127.0.0.1:5000](http://127.0.0.1:5000)
*   **Login**: Use the password you hashed in Step 4.
*   **Features**: View the dashboard widgets (Note: The Dropbox widget is currently a UI placeholder and is not yet wired to the API).

### Running the Storage API (Backend)
The API handles actual file operations.
```bash
uvicorn app.main:app --reload
```
*   **URL**: [http://127.0.0.1:8000](http://127.0.0.1:8000)
*   **Swagger Docs**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) - Test endpoints directly from the browser.

### API Endpoints
*   `POST /upload`: Upload a file to GCS.
*   `GET /files`: List all files.
*   `GET /files/{filename}`: Download a file.
*   `DELETE /files/{filename}`: Delete a file.

---

## Application Structure

```text
.
├── boot.py             # Main entry point (starts both services)
├── app.py              # Flask Dashboard entry point
├── generate_hash.py    # Password hashing utility
├── app/                # FastAPI Application Package
│   ├── main.py         # API entry point & routes
│   ├── storage.py      # GCS interaction logic
│   └── config.py       # API Configuration
├── infra/              # Terraform Infrastructure
└── templates/          # HTML Templates for Dashboard
```
