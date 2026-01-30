# Personal Dashboard

A simple, secure, password-protected dashboard with a "Personal Dropbox" placeholder.

## Setup

1.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

2.  **Configuration:**
    *   The project uses a `.env` file to store the secret key and the password hash.
    *   To generate a new password hash, run the `generate_hash.py` script:
        ```bash
        python generate_hash.py
        ```
    *   Update the `ADMIN_PASSWORD_HASH` in `.env` with the output from the script.
    *   Set `API_KEY` in `.env` for the backend API security.
    *   (Optional) Update `SECRET_KEY` in `.env` for production security.

3.  **Run the Application:**
    ```bash
    python dashboard.py
    ```
    The application will start at `http://127.0.0.1:5000`.

## Features

*   **Secure Authentication:** Password-based login using bcrypt hashing.
*   **Tidy UI:** Clean interface built with Tailwind CSS.
*   **Dashboard:**
    *   Dropbox-style drag-and-drop placeholder.
    *   System Status placeholder.
    *   Quick Notes placeholder.
    *   Analytics placeholder.
