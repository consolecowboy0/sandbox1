
import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    print("SKIPPING: No API Key found")
    exit(0)

genai.configure(api_key=api_key)

try:
    model = genai.GenerativeModel('gemini-2.5-pro')
    response = model.generate_content("Hello, are you there?")
    print(f"SUCCESS: {response.text}")
except Exception as e:
    print(f"FAILURE: {e}")
    exit(1)
