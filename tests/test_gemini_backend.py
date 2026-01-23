import requests
import json
import time

def test_analyze_food():
    url = "http://127.0.0.1:8000/analyze-food"
    payload = {"text": "I ate a large banana and a cup of black coffee"}
    headers = {"Content-Type": "application/json"}

    print(f"Testing {url} with payload: {payload}")
    
    try:
        response = requests.post(url, json=payload, headers=headers)
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            print("Response JSON:")
            print(json.dumps(response.json(), indent=2))
            
            data = response.json()
            assert "items" in data
            assert "total_calories" in data
            assert "summary" in data
            print("\n✅ Verification Successful: API returned structured data.")
        else:
            print(f"❌ Error: {response.text}")

    except Exception as e:
        print(f"❌ Connection Error: {e}")
        print("Make sure the server is running and GOOGLE_API_KEY is set.")

if __name__ == "__main__":
    test_analyze_food()
