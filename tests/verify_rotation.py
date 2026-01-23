import os
import sys
import unittest
from io import BytesIO
from PIL import Image

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from importlib.util import spec_from_file_location, module_from_spec
spec = spec_from_file_location("root_app", os.path.join(os.path.dirname(__file__), "../app.py"))
root_app = module_from_spec(spec)
sys.modules["root_app"] = root_app
spec.loader.exec_module(root_app)

app = root_app.app
User = root_app.User
from unittest.mock import MagicMock, patch

class TestRotation(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        app.config['WTF_CSRF_ENABLED'] = False
        app.config['SECRET_KEY'] = 'test'
        self.client = app.test_client()

    @patch('root_app.bcrypt.check_password_hash', return_value=True)
    def login(self, mock_bcrypt):
        self.client.post('/login', data={'password': 'password'})

    @patch('app.storage.get_bucket')
    def test_rotate_image(self, mock_get_bucket):
        # Mock GCS bucket and blob
        mock_bucket = MagicMock()
        mock_blob = MagicMock()
        mock_get_bucket.return_value = mock_bucket
        mock_bucket.blob.return_value = mock_blob
        mock_blob.exists.return_value = True

        # Create a dummy image (100x50)
        img = Image.new('RGB', (100, 50), color='red')
        img_byte_arr = BytesIO()
        img.save(img_byte_arr, format='JPEG')
        img_bytes = img_byte_arr.getvalue()

        # storage.py uses blob.download_as_bytes()
        mock_blob.download_as_bytes.return_value = img_bytes
        
        # storage.py uses blob.content_type
        mock_blob.content_type = 'image/jpeg'

        # Login
        self.login()

        # Call rotate API
        response = self.client.post('/api/rotate-image', json={
            'filename': 'test.jpg',
            'angle': 90
        })

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['success'], True)

        # Verify upload_from_file was called
        self.assertTrue(mock_blob.upload_from_file.called)
        
        # Verify the image uploaded has swapped dimensions (50x100)
        args, _ = mock_blob.upload_from_file.call_args
        uploaded_file = args[0]
        uploaded_img = Image.open(uploaded_file)
        self.assertEqual(uploaded_img.size, (50, 100))
        print("Verification Successful: Image rotated from 100x50 to 50x100")

if __name__ == '__main__':
    unittest.main()
