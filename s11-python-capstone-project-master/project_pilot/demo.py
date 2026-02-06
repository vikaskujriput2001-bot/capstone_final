"""
Quick Demo Script for Project Pilot API
Tests all major features with sample data.
"""
import requests
import json
from typing import Dict, Any

BASE_URL = "http://localhost:8000"

if __name__ == "__main__":
    try:
        # User Onboarding
        response = requests.post(
            f"{BASE_URL}/profile/onboard/day-role",
            json={
                "user_id": "demo_user_001",
                "name": "Alex Chen",
                "email": "alex@techcorp.com",
                "job_title": "Senior Software Engineer",
                "seniority_level": "Senior",
                "main_skills": ["Python", "FastAPI", "System Design"],
                "career_goals": ["AI & ML", "Tech Leadership"],
                "hours_available": 50
            }
        )
        user_id = "demo_user_001"
        
        # Goal Chunking - Get LLM Raw Output
        response = requests.post(
            f"{BASE_URL}/planner/chunk",
            json={
                "user_id": user_id,
                "goal": "Build a production-ready AI microservice with FastAPI",
                "available_time_minutes": 240,
                "goal_deadline": "2026-02-15"
            }
        )
        
        data = response.json()
        print(data.get("llm_raw", "No LLM output available"))
        
    except requests.exceptions.ConnectionError:
        print("Error: Cannot connect to server. Make sure it's running on http://localhost:8000")
    except Exception as e:
        print(f"Error: {e}")
