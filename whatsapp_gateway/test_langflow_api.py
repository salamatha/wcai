"""
Test script to verify Langflow API is accessible and working.
"""

import os
import sys

import httpx
from dotenv import load_dotenv

load_dotenv()

# Configuration
LANGFLOW_BASE_URL = os.getenv("LANGFLOW_BASE_URL", "http://localhost:7860")
LANGFLOW_API_KEY = os.getenv("LANGFLOW_API_KEY", "")
LANGFLOW_FLOW_ID = os.getenv("LANGFLOW_FLOW_ID", "")


def test_langflow_api():
    """Test Langflow API endpoint."""
    print("=" * 60)
    print("Testing Langflow API")
    print("=" * 60)
    print(f"Base URL: {LANGFLOW_BASE_URL}")
    print(f"Flow ID: {LANGFLOW_FLOW_ID}")
    print(f"API Key: {LANGFLOW_API_KEY[:20]}..." if LANGFLOW_API_KEY else "NOT SET")
    print()

    url = f"{LANGFLOW_BASE_URL}/api/v1/run/{LANGFLOW_FLOW_ID}"
    
    payload = {
        "input_value": "Hello, this is a test",
        "input_type": "chat",
        "output_type": "chat",
        "output_component": "",
        "tweaks": None,
        "stream": False,
    }

    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    
    if LANGFLOW_API_KEY:
        headers["x-api-key"] = LANGFLOW_API_KEY

    print(f"Testing: POST {url}")
    print(f"Payload: {payload}")
    print()

    try:
        with httpx.Client(timeout=30.0) as client:
            response = client.post(url, json=payload, headers=headers)
            
            print(f"Status Code: {response.status_code}")
            print(f"Content-Type: {response.headers.get('content-type', 'N/A')}")
            print(f"Response Length: {len(response.text)} bytes")
            print()
            
            # Check if it's HTML
            if response.text.strip().lower().startswith("<!doctype html>") or "<html" in response.text.lower():
                print("ERROR: Langflow returned HTML (frontend page) instead of JSON!")
                print("This indicates an authentication or redirect issue.")
                print()
                print("Possible causes:")
                print("  1. API key is invalid or not accepted")
                print("  2. Langflow requires different authentication")
                print("  3. The endpoint is redirecting to frontend")
                print()
                print("Response preview (first 200 chars):")
                print(response.text[:200])
                return False
            
            # Try to parse JSON
            try:
                result = response.json()
                print("SUCCESS: Received valid JSON response!")
                print(f"Response type: {type(result)}")
                print(f"Response keys: {list(result.keys()) if isinstance(result, dict) else 'N/A'}")
                print()
                print("Full response:")
                import json
                print(json.dumps(result, indent=2)[:1000])  # First 1000 chars
                return True
            except ValueError as e:
                print(f"ERROR: Response is not valid JSON: {e}")
                print("Response content (first 500 chars):")
                print(response.text[:500])
                return False
                
    except httpx.RequestError as e:
        print(f"ERROR: Request failed: {e}")
        return False
    except Exception as e:
        print(f"ERROR: Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    if not LANGFLOW_FLOW_ID:
        print("ERROR: LANGFLOW_FLOW_ID is not set in environment variables!")
        sys.exit(1)
    
    success = test_langflow_api()
    sys.exit(0 if success else 1)

