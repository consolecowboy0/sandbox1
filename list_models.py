from google import genai
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    print("No API key found")
    exit(1)

client = genai.Client(api_key=api_key)

print("Listing models...")
for m in client.models.list():
    print(m.name)
