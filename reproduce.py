import requests
import json
import os

BASE_URL = "http://localhost:8000"

def test_analyze():
    print("Testing /analyze-food...")
    payload = {"text": "I had a banana and a cup of coffee"}
    try:
        response = requests.post(f"{BASE_URL}/analyze-food", json=payload)
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            print("Response:", json.dumps(response.json(), indent=2))
        else:
            print("Error Response:", response.text)
    except Exception as e:
        print(f"Request failed: {e}")

def test_log():
    print("\nTesting /log-food (GET)...")
    try:
        response = requests.get(f"{BASE_URL}/log-food")
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            print("Response:", json.dumps(response.json(), indent=2))
        else:
            print("Error Response:", response.text)
    except Exception as e:
        print(f"Request failed: {e}")

if __name__ == "__main__":
    test_analyze()
    test_log()
