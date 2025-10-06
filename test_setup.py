"""
Quick test script to verify Flask app is working
Run: python test_setup.py
"""

import requests
import sys

def test_api():
    """Test basic API endpoints"""
    base_url = "http://localhost:5000"
    
    print("Testing ScoreCreate API...")
    print("=" * 50)
    
    # Test root endpoint
    print("\n1. Testing root endpoint (/)...")
    try:
        response = requests.get(f"{base_url}/")
        if response.status_code == 200:
            print("✓ Root endpoint working")
            print(f"  Response: {response.json()}")
        else:
            print(f"✗ Root endpoint failed with status {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("✗ Could not connect to API. Is the server running?")
        print("  Run: python app.py")
        print("  Or with Docker: docker-compose up")
        return False
    
    # Test API root
    print("\n2. Testing API root (/api)...")
    try:
        response = requests.get(f"{base_url}/api")
        if response.status_code == 200:
            print("✓ API root working")
            print(f"  Response: {response.json()}")
        else:
            print(f"✗ API root failed with status {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False
    
    # Test health endpoint
    print("\n3. Testing health endpoint (/api/health)...")
    try:
        response = requests.get(f"{base_url}/api/health")
        if response.status_code == 200:
            data = response.json()
            print("✓ Health check passed")
            print(f"  Status: {data.get('status')}")
            print(f"  Version: {data.get('version')}")
            print(f"  Timestamp: {data.get('timestamp')}")
        else:
            print(f"✗ Health check failed with status {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False
    
    # Test 404 handling
    print("\n4. Testing 404 error handling...")
    try:
        response = requests.get(f"{base_url}/api/nonexistent")
        if response.status_code == 404:
            print("✓ 404 handling working")
            print(f"  Response: {response.json()}")
        else:
            print(f"✗ Expected 404, got {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False
    
    print("\n" + "=" * 50)
    print("✓ All tests passed! API is working correctly.")
    print("=" * 50)
    return True

if __name__ == "__main__":
    success = test_api()
    sys.exit(0 if success else 1)

