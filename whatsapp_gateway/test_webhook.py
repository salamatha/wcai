"""
Test script to verify the webhook verification endpoint is working correctly.
Run this script to test your webhook setup before configuring in WhatsApp.
"""

import os
import sys

import httpx
from dotenv import load_dotenv

load_dotenv()

# Configuration
BASE_URL = os.getenv("GATEWAY_URL", "http://localhost:8000")
VERIFY_TOKEN = os.getenv("WA_VERIFY_TOKEN", "")


def test_debug_endpoint():
    """Test the debug endpoint."""
    print("=" * 60)
    print("Testing Debug Endpoint")
    print("=" * 60)
    try:
        response = httpx.get(f"{BASE_URL}/webhook/whatsapp/debug", timeout=10.0)
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Verify Token Configured: {data.get('verify_token_configured', False)}")
            print(f"Verify Token Preview: {data.get('verify_token_preview', 'N/A')}")
            print("✅ Debug endpoint accessible")
        else:
            print(f"❌ Debug endpoint returned {response.status_code}")
    except Exception as e:
        print(f"❌ ERROR accessing debug endpoint: {e}")
    print()


def test_verification_endpoint():
    """Test the webhook verification endpoint."""
    print("=" * 60)
    print("Testing WhatsApp Webhook Verification Endpoint")
    print("=" * 60)
    print(f"Gateway URL: {BASE_URL}")
    print(f"Verify Token: {VERIFY_TOKEN[:10]}..." if VERIFY_TOKEN else "⚠️  WA_VERIFY_TOKEN not set!")
    print()
    
    if not VERIFY_TOKEN:
        print("⚠️  SKIPPING TESTS: WA_VERIFY_TOKEN not set!")
        print("Please set WA_VERIFY_TOKEN in your .env file first.")
        return

    # Test 1: Correct verification
    print("Test 1: Correct verification (should return challenge)")
    print("-" * 60)
    test_challenge = "1234567890"
    try:
        response = httpx.get(
            f"{BASE_URL}/webhook/whatsapp/verify",
            params={
                "mode": "subscribe",
                "token": VERIFY_TOKEN,
                "challenge": test_challenge,
            },
            timeout=10.0,
        )
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        print(f"Content-Type: {response.headers.get('content-type', 'N/A')}")
        
        if response.status_code == 200 and response.text == test_challenge:
            print("✅ SUCCESS: Verification endpoint works correctly!")
        else:
            print("❌ FAILED: Response doesn't match expected challenge")
    except Exception as e:
        print(f"❌ ERROR: {e}")
    
    print()

    # Test 2: Wrong token
    print("Test 2: Wrong token (should return 403)")
    print("-" * 60)
    try:
        response = httpx.get(
            f"{BASE_URL}/webhook/whatsapp/verify",
            params={
                "mode": "subscribe",
                "token": "wrong_token",
                "challenge": test_challenge,
            },
            timeout=10.0,
        )
        print(f"Status Code: {response.status_code}")
        if response.status_code == 403:
            print("✅ SUCCESS: Correctly rejects wrong token")
        else:
            print(f"❌ FAILED: Expected 403, got {response.status_code}")
    except Exception as e:
        print(f"❌ ERROR: {e}")
    
    print()

    # Test 3: Missing parameters
    print("Test 3: Missing parameters (should return 403)")
    print("-" * 60)
    try:
        response = httpx.get(
            f"{BASE_URL}/webhook/whatsapp/verify",
            params={"mode": "subscribe"},
            timeout=10.0,
        )
        print(f"Status Code: {response.status_code}")
        if response.status_code == 403:
            print("✅ SUCCESS: Correctly rejects missing token")
        else:
            print(f"⚠️  WARNING: Expected 403, got {response.status_code}")
    except Exception as e:
        print(f"❌ ERROR: {e}")
    
    print()
    print("=" * 60)
    print("Testing Complete")
    print("=" * 60)
    print()
    print("Next Steps:")
    print("1. Make sure your gateway is publicly accessible (use ngrok)")
    print("2. Set WA_VERIFY_TOKEN in your .env file")
    print("3. Use the same token in WhatsApp webhook configuration")
    print("4. Set callback URL to: https://your-domain.com/webhook/whatsapp")
    print("5. Subscribe to 'messages' field in WhatsApp webhook settings")


if __name__ == "__main__":
    if not VERIFY_TOKEN:
        print("⚠️  WARNING: WA_VERIFY_TOKEN is not set in environment variables!")
        print("Please set it in your .env file or export it before running this test.")
        print()
    
    try:
        test_debug_endpoint()
        test_verification_endpoint()
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Unexpected error: {e}")
        sys.exit(1)

