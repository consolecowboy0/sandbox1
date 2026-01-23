import os
import io
import logging
from google.cloud import storage
from pdf2image import convert_from_path
from dotenv import load_dotenv

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def process_pdfs():
    # Load environment variables
    load_dotenv()
    bucket_name = os.getenv("BUCKET_NAME")
    
    if not bucket_name:
        logging.error("BUCKET_NAME not found in environment variables.")
        return

    # Check for credentials.json
    creds_path = os.path.abspath("credentials.json")
    if os.path.exists(creds_path):
        os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = creds_path
        logging.info(f"Using credentials from: {creds_path}")
    else:
        logging.warning(f"credentials.json not found at {creds_path}, hoping for ADC.")

    # Initialize GCS client
    try:
        storage_client = storage.Client()
        bucket = storage_client.bucket(bucket_name)
        logging.info(f"Connected to bucket: {bucket_name}")
    except Exception as e:
        logging.error(f"Failed to connect to GCS: {e}")
        return

    # List all blobs
    blobs = bucket.list_blobs()
    
    # Filter for PDFs, excluding those already in the target pdf folder
    pdf_blobs = [b for b in blobs if b.name.lower().endswith('.pdf') and not b.name.startswith('pdf/')]
    
    if not pdf_blobs:
        logging.info("No new PDFs found to process.")
        return

    logging.info(f"Found {len(pdf_blobs)} PDFs to process.")

    for blob in pdf_blobs:
        logging.info(f"Processing: {blob.name}")
        
        local_pdf_path = f"temp_{os.path.basename(blob.name)}"
        
        try:
            # Download PDF
            blob.download_to_filename(local_pdf_path)
            
            # Convert to images
            try:
                images = convert_from_path(local_pdf_path)
            except Exception as e:
                logging.error(f"Failed to convert PDF {blob.name}: {e}")
                if os.path.exists(local_pdf_path):
                    os.remove(local_pdf_path)
                continue

            base_name = os.path.splitext(os.path.basename(blob.name))[0]
            
            # Upload images
            for i, image in enumerate(images):
                # If single page, no index needed? Or always index? 
                # Request says "convert all pdf files to jpeg files". 
                # Usually page 1 is the thumbnail/main one, but let's save all.
                # If there is only 1 page, maybe keep clean name, but page numbers are safer.
                suffix = f"_{i+1}" if len(images) > 1 else ""
                jpeg_filename = f"{base_name}{suffix}.jpg"
                remote_jpeg_path = f"jpeg/{jpeg_filename}"
                
                # Save to bytes buffer
                img_byte_arr = io.BytesIO()
                image.save(img_byte_arr, format='JPEG')
                img_byte_arr.seek(0)
                
                # Upload JPEG
                new_blob = bucket.blob(remote_jpeg_path)
                new_blob.upload_from_file(img_byte_arr, content_type='image/jpeg')
                logging.info(f"Uploaded: {remote_jpeg_path}")

            # Organization: Move PDF to /pdf
            target_pdf_name = f"pdf/{os.path.basename(blob.name)}"
            bucket.copy_blob(blob, bucket, target_pdf_name)
            logging.info(f"Copied PDF to: {target_pdf_name}")
            
            # Delete original PDF
            blob.delete()
            logging.info(f"Deleted original PDF: {blob.name}")

        except Exception as e:
            logging.error(f"Error processing {blob.name}: {e}")
        finally:
            # Cleanup local file
            if os.path.exists(local_pdf_path):
                os.remove(local_pdf_path)

    logging.info("Processing complete.")

if __name__ == "__main__":
    process_pdfs()
