"""
Test script for backend API endpoints.
Run this after starting your backend server to verify all endpoints work.
"""
import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_health_check():
    """Test root endpoint"""
    print("Testing health check...")
    response = requests.get(f"{BASE_URL}/")
    assert response.status_code == 200
    print("✓ Health check passed")

def test_auth_flow():
    """Test registration and login"""
    print("\nTesting authentication...")
    
    # Register a test user
    register_data = {
        "username": f"testuser_{int(time.time())}",
        "email": f"test_{int(time.time())}@example.com",
        "password": "testpass123"
    }
    
    response = requests.post(f"{BASE_URL}/api/v1/auth/register", json=register_data)
    print(f"Registration status: {response.status_code}")
    if response.status_code == 200:
        print("✓ Registration successful")
        user_data = response.json()
    else:
        print(f"Registration error: {response.text}")
        return None
    
    # Login
    login_data = {
        "username": register_data["username"],
        "password": register_data["password"]
    }
    
    response = requests.post(f"{BASE_URL}/api/v1/auth/login", json=login_data)
    print(f"Login status: {response.status_code}")
    if response.status_code == 200:
        print("✓ Login successful (cookie set)")
        # Create session with cookies
        session = requests.Session()
        session.cookies.update(response.cookies)
        return session, user_data
    else:
        print(f"Login error: {response.text}")
        return None

def test_upload_image(session, test_image_path="test_image.jpg"):
    """Test image upload"""
    print("\nTesting image upload...")
    
    # Create a simple test image if it doesn't exist
    from PIL import Image
    import os
    if not os.path.exists(test_image_path):
        img = Image.new('RGB', (100, 100), color='red')
        img.save(test_image_path)
        print(f"Created test image: {test_image_path}")
    
    with open(test_image_path, 'rb') as f:
        files = {'image': f}
        data = {
            'title': 'Test Design',
            'description': 'Testing upload endpoint',
            'style': 'minimal'
        }
        response = session.post(f"{BASE_URL}/api/v1/designs/upload", files=files, data=data)
    
    if response.status_code == 200:
        design = response.json()
        print(f"✓ Upload successful - Design ID: {design['id']}")
        return design
    else:
        print(f"Upload error: {response.text}")
        return None

def test_list_designs(session):
    """Test listing designs"""
    print("\nTesting list designs...")
    response = session.get(f"{BASE_URL}/api/v1/designs/list_uploaded")
    
    if response.status_code == 200:
        designs = response.json()
        print(f"✓ Found {len(designs)} designs")
        return designs
    else:
        print(f"List error: {response.text}")
        return []

def test_stylize_design(session, design_id):
    """Test stylization endpoint"""
    print(f"\nTesting stylization for design {design_id}...")
    print("NOTE: This will load the Stable Diffusion model (may take time)...")
    
    response = session.post(f"{BASE_URL}/api/v1/designs/{design_id}/stylize")
    
    if response.status_code == 200:
        design = response.json()
        print(f"✓ Stylization successful")
        if design.get('ai_result_url'):
            print(f"  AI result: {design['ai_result_url']}")
        return design
    else:
        print(f"Stylization error: {response.text}")
        print("  (This is expected if ML dependencies are not installed)")
        return None

def test_recommendations():
    """Test recommendations endpoints"""
    print("\nTesting recommendations...")
    
    # Test search
    response = requests.get(f"{BASE_URL}/api/v1/recommendations/search?style=minimal&limit=5")
    if response.status_code == 200:
        print("✓ Search endpoint works")
    else:
        print(f"Search error: {response.status_code} - {response.text}")
    
    # Test trending
    response = requests.get(f"{BASE_URL}/api/v1/recommendations/trending?limit=5")
    if response.status_code == 200:
        print("✓ Trending endpoint works")
    else:
        print(f"Trending error: {response.status_code} - {response.text}")
    
    # Test inspirations
    response = requests.get(f"{BASE_URL}/api/v1/recommendations/inspirations?limit=3")
    if response.status_code == 200:
        print("✓ Inspirations endpoint works")
    else:
        print(f"Inspirations error: {response.status_code} - {response.text}")

def main():
    """Run all tests"""
    print("=" * 50)
    print("Home Interior AI - Backend API Test Suite")
    print("=" * 50)
    
    try:
        test_health_check()
        
        auth_result = test_auth_flow()
        if not auth_result:
            print("\n❌ Authentication failed - stopping tests")
            return
        
        session, user_data = auth_result
        
        design = test_upload_image(session)
        if design:
            design_id = design['id']
            
            test_list_designs(session)
            
            # Test stylization (may fail if ML deps not installed - that's okay)
            test_stylize_design(session, design_id)
        
        test_recommendations()
        
        print("\n" + "=" * 50)
        print("✓ All tests completed!")
        print("=" * 50)
        
    except requests.exceptions.ConnectionError:
        print("\n❌ Cannot connect to backend server!")
        print("   Make sure the backend is running on http://localhost:8000")
        print("   Start it with: cd backend && uvicorn app.main:app --reload")
    except Exception as e:
        print(f"\n❌ Test error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
