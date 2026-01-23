import pytest
import sys
import os
from importlib.util import spec_from_file_location, module_from_spec
from unittest.mock import patch

# Dynamically import the root app.py to avoid conflict with the 'app' package
spec = spec_from_file_location("root_app", os.path.join(os.path.dirname(__file__), "../app.py"))
root_app = module_from_spec(spec)
sys.modules["root_app"] = root_app
spec.loader.exec_module(root_app)

app = root_app.app
User = root_app.User
login_manager = root_app.login_manager

@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False
    app.config['SECRET_KEY'] = 'test_key'
    # Mock the user loader logic if needed, but the simple one in app.py works with 'admin'
    
    with app.test_client() as client:
        with app.app_context():
            yield client

def test_index_requires_login(client):
    """Test that accessing / requires login and redirects to /login"""
    response = client.get('/', follow_redirects=False)
    assert response.status_code == 302
    assert '/login' in response.headers['Location']

def test_dashboard_requires_login(client):
    """Test that accessing /secure-storage requires login and redirects to /login"""
    response = client.get('/secure-storage', follow_redirects=False)
    assert response.status_code == 302
    assert '/login' in response.headers['Location']

def test_login_flow(client):
    """Test that logging in works and redirects to the index page"""
    # First, we need to mock or ensure the password check passes.
    # The app uses os.getenv('ADMIN_PASSWORD_HASH'). 
    # For testing, we might need to mock bcrypt or set a known hash.
    # Since we can't easily set the env var for the *already imported* app easily without reloading,
    # let's try to patch the check_password_hash.
    
    from unittest.mock import patch
    
    with patch('root_app.bcrypt.check_password_hash', return_value=True):
        response = client.post('/login', data={'password': 'any_password'}, follow_redirects=False)
        assert response.status_code == 302
        assert '/' in response.headers['Location'] # Should redirect to root (portal)
        
        # Now verify we can access the protected pages
        # Following redirects to check the final page
        response = client.get('/', follow_redirects=True)
        assert response.status_code == 200
        assert b'Portal' in response.data or b'Nexus Portal' in response.data

def test_dashboard_access_after_login(client):
    """Test that dashboard is accessible after login"""
    from flask_login import login_user
    
    # Manually log in a user for this test
    with client.session_transaction() as sess:
        # Flask-Login uses '_user_id' in session
        pass

    # Updated patch target to use the injected module name 'root_app'
    with patch('root_app.bcrypt.check_password_hash', return_value=True):
        client.post('/login', data={'password': 'any_password'})
        
        response = client.get('/secure-storage')
        assert response.status_code == 200
        assert b'Dashboard' in response.data
