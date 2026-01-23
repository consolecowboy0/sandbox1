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
The API uses **Application Default Credentials (ADC)** to access GCS. You must be authenticated locally:
```bash
gcloud auth application-default login
```
Ensure the authenticated account has `Storage Object Admin` permissions on the bucket.

---

## Usage

### Running the Dashboard (Frontend)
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
├── app.py              # Flask Dashboard entry point
├── generate_hash.py    # Password hashing utility
├── app/                # FastAPI Application Package
│   ├── main.py         # API entry point & routes
│   ├── storage.py      # GCS interaction logic
│   └── config.py       # API Configuration
├── infra/              # Terraform Infrastructure
└── templates/          # HTML Templates for Dashboard
```
