import sys
import os
import unittest
from unittest.mock import patch

# Adjust path to import app from root
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Mock env before import to avoid errors if .env is missing or invalid
with patch.dict(os.environ, {'SECRET_KEY': 'testing', 'ADMIN_PASSWORD_HASH': 'testing'}):
    from app import app, bcrypt

class TestFlaskFlashMessages(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        self.client = app.test_client()

    def test_flash_message_accessibility(self):
        # Mock check_password_hash to ensure login fails gracefully without hitting actual bcrypt logic with invalid hash
        with patch.object(bcrypt, 'check_password_hash', return_value=False):
            # Login failure triggers the flash message
            response = self.client.post('/login', data={'password': 'wrong'})

            html = response.get_data(as_text=True)

            # Verify the message text is present
            self.assertIn('Invalid password', html)

            # THESE ASSERTIONS DEFINE THE SUCCESS CRITERIA FOR PALETTE
            # They verify the accessibility enhancements.

            # 1. Improved Contrast (Red-600)
            self.assertIn('bg-red-600', html, "Should use bg-red-600 for better contrast")
            self.assertNotIn('bg-red-500', html, "Should not use bg-red-500")

            # 2. ARIA Role
            self.assertIn('role="alert"', html, "Should have role='alert' for screen readers")

            # 3. Visual Icon
            self.assertIn('<svg', html, "Should include an icon for visual cues")

if __name__ == '__main__':
    unittest.main()
