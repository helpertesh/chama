import requests
import json

# Test the registration and login API endpoints
BASE_URL = "http://127.0.0.1:8000/api/accounts"

def test_registration():
    """Test user registration"""
    print("Testing user registration...")
    
    registration_data = {
        "username": "testuser",
        "email": "test@example.com",
        "first_name": "Test",
        "last_name": "User",
        "phone_number": "+254700123456",
        "password1": "TestPass123!",
        "password2": "TestPass123!"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/register/", json=registration_data)
        print(f"Registration Status Code: {response.status_code}")
        print(f"Registration Response: {response.json()}")
        return response.status_code == 201
    except Exception as e:
        print(f"Registration Error: {e}")
        return False

def test_login():
    """Test user login"""
    print("\nTesting user login...")
    
    login_data = {
        "email": "test@example.com",
        "password": "TestPass123!"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/login/", json=login_data)
        print(f"Login Status Code: {response.status_code}")
        print(f"Login Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"Login Error: {e}")
        return False

def test_user_profile():
    """Test getting user profile"""
    print("\nTesting user profile...")
    
    # First login to get token
    login_data = {
        "email": "test@example.com",
        "password": "TestPass123!"
    }
    
    try:
        login_response = requests.post(f"{BASE_URL}/login/", json=login_data)
        if login_response.status_code == 200:
            token = login_response.json().get('token')
            headers = {'Authorization': f'Token {token}'}
            
            profile_response = requests.get(f"{BASE_URL}/profile/", headers=headers)
            print(f"Profile Status Code: {profile_response.status_code}")
            print(f"Profile Response: {profile_response.json()}")
            return profile_response.status_code == 200
        else:
            print("Login failed, cannot test profile")
            return False
    except Exception as e:
        print(f"Profile Error: {e}")
        return False

if __name__ == "__main__":
    print("=== JosephBank AI Backend API Tests ===\n")
    
    # Test registration
    reg_success = test_registration()
    
    # Test login
    login_success = test_login()
    
    # Test profile (only if login was successful)
    if login_success:
        profile_success = test_user_profile()
    else:
        profile_success = False
    
    print(f"\n=== Test Results ===")
    print(f"Registration: {'✓ PASS' if reg_success else '✗ FAIL'}")
    print(f"Login: {'✓ PASS' if login_success else '✗ FAIL'}")
    print(f"Profile: {'✓ PASS' if profile_success else '✗ FAIL'}")
    
    if all([reg_success, login_success, profile_success]):
        print("\n🎉 All tests passed! Your Django backend is working correctly.")
    else:
        print("\n❌ Some tests failed. Please check the server logs.")
