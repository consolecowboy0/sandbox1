import sys
import os
import pytest
import importlib.util

# Helper to load app.py despite the name conflict with app/ directory
def load_flask_app():
    # Try direct import first, but it likely hits the directory
    try:
        # If app.py is in the current directory and sys.path has .
        spec = importlib.util.spec_from_file_location("root_app", "app.py")
        if spec and spec.loader:
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.app
    except Exception as e:
        print(f"Error loading app.py: {e}")
    return None

flask_app = load_flask_app()

@pytest.fixture
def client():
    if not flask_app:
        pytest.fail("Could not load Flask app from app.py")
    flask_app.config['TESTING'] = True
    with flask_app.test_client() as client:
        yield client

def test_login_page_renders(client):
    response = client.get('/login')
    assert response.status_code == 200
    assert b'Login' in response.data
    assert b'name="password"' in response.data

def test_password_toggle_elements(client):
    """Test that verifies the presence of the toggle button and script"""
    response = client.get('/login')
    assert response.status_code == 200

    # Check for the button and aria-label
    assert b'aria-label="Show password"' in response.data
    assert b'onclick="togglePassword(this)"' in response.data

    # Check for the SVGs
    assert b'id="eye-icon"' in response.data
    assert b'id="eye-slash-icon"' in response.data

    # Check for the script
    assert b'function togglePassword(button)' in response.data
