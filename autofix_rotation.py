import os
import json
import logging
import io
import argparse
from dotenv import load_dotenv
from google.cloud import storage
import google.generativeai as genai
from PIL import Image

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Load environment
load_dotenv()

# Configuration
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
BUCKET_NAME = os.getenv("BUCKET_NAME", "dustin-mirror-123")

if not GOOGLE_API_KEY:
    logger.error("GOOGLE_API_KEY not set.")
    exit(1)

# specific credential loading
cred_path = os.path.join(os.path.dirname(__file__), 'credentials.json')
if os.path.exists(cred_path):
    os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = cred_path
    logger.info(f"Using credentials from {cred_path}")

genai.configure(api_key=GOOGLE_API_KEY)

# Gemini Model
# We use a lower temperature for deterministic output
model = genai.GenerativeModel(
    model_name='gemini-2.0-flash',
    generation_config={
        "response_mime_type": "application/json", 
        "temperature": 0.0
    }
)

def get_rotation_angle(image_bytes):
    """
    Asks Gemini 2.0 Flash to identify the rotation needed.
    Returns: int (0, 90, 180, 270) representing DEGREES CLOCKWISE to rotate the image to be upright.
    """
    try:
        # Create a PIL image to pass to Gemini? 
        # Actually Gemini accepts bytes directly if we wrap it right, but genai library handles PIL Image best.
        img = Image.open(io.BytesIO(image_bytes))
        
        prompt = """
        Analyze this image's orientation. 
        How many degrees CLOCKWISE must I rotate this image for it to be upright?
        Options: 0 (already upright), 90, 180, 270.
        
        Return JSON: {"rotation_needed": int}
        """
        
        response = model.generate_content([prompt, img])
        data = json.loads(response.text)
        return data.get("rotation_needed", 0)
    except Exception as e:
        logger.error(f"Error getting rotation from Gemini: {e}")
        return 0

def process_images(dry_run=False):
    """
    Iterates through 'jpeg/' folder in GCS, checks rotation, and fixes it.
    """
    storage_client = storage.Client()
    bucket = storage_client.bucket(BUCKET_NAME)
    
    # List all objects in jpeg/ prefix
    blobs = bucket.list_blobs(prefix="jpeg/")
    
    count = 0
    rotated_count = 0
    
    for blob in blobs:
        if blob.name.endswith('/'): # Skip directory markers
            continue
            
        if not blob.name.lower().endswith(('.jpg', '.jpeg')):
            continue
            
        logger.info(f"Processing {blob.name}...")
        
        try:
            image_bytes = blob.download_as_bytes()
            
            # 1. Ask Gemini
            rotation = get_rotation_angle(image_bytes)
            
            if rotation == 0:
                logger.info(f"  -> Upright (0 degrees). Skipping.")
                continue
                
            logger.info(f"  -> NEEDS ROTATION: {rotation} degrees clockwise.")
            rotated_count += 1
            
            if dry_run:
                logger.info("  -> [DRY RUN] Would rotate and save.")
                continue
            
            # 2. Rotate with Pillow
            # Pillow rotate is counter-clockwise, so we use negative.
            # expand=True ensures the canvas resizes to fit the rotated image
            with Image.open(io.BytesIO(image_bytes)) as img:
                # Exif orientation can sometimes interfere. We should ideally strip it or apply it first.
                # For this task, we assume the pixel data is what Gemini sees, and we rotate pixels.
                # However, if we save it back, we should be careful about EXIF. 
                # Let's just rotate the pixels and save without specific EXIF preservation to avoid easy conflicts,
                # or trust PIL defaults.
                
                rotated_img = img.rotate(-rotation, expand=True)
                
                output_buffer = io.BytesIO()
                # Save as JPEG. optimization helps. keep quality high.
                rotated_img.save(output_buffer, format="JPEG", quality=95)
                output_buffer.seek(0)
                
                # 3. Upload back to GCS
                blob.upload_from_file(output_buffer, content_type=blob.content_type)
                logger.info(f"  -> Rotated and saved to GCS.")
                
        except Exception as e:
            logger.error(f"Failed to process {blob.name}: {e}")
            
        count += 1
        
    logger.info(f"Finished. Processed {count} images. Rotated {rotated_count}.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Auto-rotate images in GCS using Gemini.")
    parser.add_argument("--dry-run", action="store_true", help="Don't actually modify files")
    args = parser.parse_args()
    
    logger.info(f"Starting rotation autofix on bucket {BUCKET_NAME}")
    process_images(dry_run=args.dry_run)
