"""
Simple test script to demonstrate the new key-value formatting
"""
import requests
import sys

BASE_URL = "http://localhost:8000"

def print_key_value(title, data, indent=0):
    """Print data in key: value format (same as demo.py)"""
    prefix = "  " * indent
    
    print(f"\n{'='*60}")
    print(f"📋 {title}")
    print(f"{'='*60}")
    
    if isinstance(data, dict):
        for key, value in data.items():
            if isinstance(value, (dict, list)):
                print(f"{prefix}{key}:")
                print_key_value_nested(value, indent + 1)
            else:
                print(f"{prefix}{key}: {value}")
    elif isinstance(data, list):
        for idx, item in enumerate(data):
            if isinstance(item, dict):
                print(f"{prefix}[{idx}]:")
                print_key_value_nested(item, indent + 1)
            else:
                print(f"{prefix}[{idx}]: {item}")

def print_key_value_nested(data, indent=0):
    """Recursively print nested data"""
    prefix = "  " * indent
    
    if isinstance(data, dict):
        for key, value in data.items():
            if isinstance(value, (dict, list)):
                print(f"{prefix}{key}:")
                print_key_value_nested(value, indent + 1)
            else:
                print(f"{prefix}{key}: {value}")
    elif isinstance(data, list):
        for idx, item in enumerate(data):
            if isinstance(item, dict):
                print(f"{prefix}[{idx}]:")
                print_key_value_nested(item, indent + 1)
            else:
                print(f"{prefix}[{idx}]: {item}")

try:
    # Test 1: Health Check
    response = requests.get(f"{BASE_URL}/health")
    print_key_value("Health Check", response.json())
    
    # Test 2: Status
    response = requests.get(f"{BASE_URL}/status")
    print_key_value("Service Status", response.json())
    
    # Test 3: User Onboarding
    response = requests.post(
        f"{BASE_URL}/profile/onboard/day-role",
        json={
            "user_id": "test_demo_user",
            "name": "Jane Smith",
            "email": "jane@example.com",
            "job_title": "Software Engineer",
            "seniority_level": "Mid",
            "main_skills": ["Python", "FastAPI", "React"],
            "career_goals": ["System Design", "Tech Leadership"],
            "hours_available": 40
        }
    )
    print_key_value("User Onboarding Response", response.json())
    
    print("\n" + "="*60)
    print("✅ Demo completed! All output is in KEY: VALUE format")
    print("="*60)
    
except requests.exceptions.ConnectionError:
    print("\n❌ Error: Cannot connect to server")
    print("Make sure the server is running: uvicorn app.main:app --host 127.0.0.1 --port 8000")
    sys.exit(1)
except Exception as e:
    print(f"\n❌ Error: {e}")
    sys.exit(1)
