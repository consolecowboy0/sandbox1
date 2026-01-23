import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    BUCKET_NAME = os.getenv("BUCKET_NAME")
    if not BUCKET_NAME:
        raise ValueError("BUCKET_NAME environment variable is not set")

config = Config()
