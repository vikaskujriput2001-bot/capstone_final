"""
Unit tests for Project Pilot API endpoints.
Tests core functionality including profile management, goal chunking, and notifications.
"""
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


class TestRoot:
    """Tests for root and health endpoints."""
    
    def test_root_endpoint(self):
        """Test root endpoint returns app info."""
        response = client.get("/")
        assert response.status_code == 200
        assert response.json()["app"] == "Project Pilot"
        assert "endpoints" in response.json()
    
    def test_health_check(self):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"
    
    def test_status_endpoint(self):
        """Test service status endpoint."""
        response = client.get("/status")
        assert response.status_code == 200
        assert "gemini_available" in response.json()


class TestProfileEndpoints:
    """Tests for user profile endpoints."""
    
    def test_onboard_with_day_role(self):
        """Test user onboarding via day role questionnaire."""
        response = client.post(
            "/profile/onboard/day-role",
            json={
                "user_id": "test_user_001",
                "name": "John Doe",
                "email": "john@example.com",
                "job_title": "Senior Backend Engineer",
                "seniority_level": "Senior",
                "main_skills": ["Python", "FastAPI", "System Design"],
                "career_goals": ["AI", "Backend Development"],
                "hours_available": 50
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["user_profile"]["name"] == "John Doe"
        assert data["user_profile"]["role"]["seniority_level"] == "Senior"
    
    def test_onboard_with_resume(self):
        """Test user onboarding via resume upload."""
        response = client.post(
            "/profile/onboard/resume",
            json={
                "user_id": "test_user_002",
                "name": "Jane Smith",
                "email": "jane@example.com",
                "resume_text": "Jane Smith\nSenior Software Engineer\nSkills: Python, Machine Learning, FastAPI\nExperience: 8 years in tech"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "test_user_002" in data["user_profile"]["user_id"]
    
    def test_get_user_profile(self):
        """Test retrieving user profile."""
        # First onboard
        client.post(
            "/profile/onboard/day-role",
            json={
                "user_id": "test_user_003",
                "name": "Alice Johnson",
                "email": "alice@example.com",
                "job_title": "Data Scientist",
                "seniority_level": "Mid",
                "main_skills": ["Python", "SQL"],
                "career_goals": ["AI", "Data Science"],
                "hours_available": 45
            }
        )
        
        # Then retrieve
        response = client.get("/profile/get/test_user_003")
        assert response.status_code == 200
        assert response.json()["name"] == "Alice Johnson"
    
    def test_get_nonexistent_user(self):
        """Test retrieving non-existent user returns 404."""
        response = client.get("/profile/get/nonexistent_user")
        assert response.status_code == 404
    
    def test_update_user_profile(self):
        """Test updating user profile."""
        # First onboard
        client.post(
            "/profile/onboard/day-role",
            json={
                "user_id": "test_user_004",
                "name": "Bob Wilson",
                "email": "bob@example.com",
                "job_title": "Junior Developer",
                "seniority_level": "Junior",
                "main_skills": ["Python"],
                "career_goals": ["Backend"],
                "hours_available": 30
            }
        )
        
        # Update
        response = client.put(
            "/profile/update/test_user_004",
            json={
                "energy_level": "high",
                "available_hours_per_week": 40
            }
        )
        
        assert response.status_code == 200
        assert response.json()["energy_level"] == "high"
    
    def test_delete_user_profile(self):
        """Test deleting user profile."""
        # First onboard
        client.post(
            "/profile/onboard/day-role",
            json={
                "user_id": "test_user_005",
                "name": "Carol Davis",
                "email": "carol@example.com",
                "job_title": "Engineer",
                "seniority_level": "Senior",
                "main_skills": ["Java"],
                "career_goals": ["Architecture"],
                "hours_available": 50
            }
        )
        
        # Delete
        response = client.delete("/profile/delete/test_user_005")
        assert response.status_code == 200
        assert response.json()["success"] is True


class TestPlannerEndpoints:
    """Tests for goal chunking and planning endpoints."""
    
    def setup_method(self):
        """Setup: Create a test user before each test."""
        self.test_user_id = "planner_test_user"
        client.post(
            "/profile/onboard/day-role",
            json={
                "user_id": self.test_user_id,
                "name": "Test Planner User",
                "email": "planner@example.com",
                "job_title": "Senior Engineer",
                "seniority_level": "Senior",
                "main_skills": ["Python", "FastAPI"],
                "career_goals": ["Backend", "Architecture"],
                "hours_available": 50
            }
        )
    
    def test_chunk_goal(self):
        """Test goal chunking functionality."""
        response = client.post(
            "/planner/chunk",
            json={
                "user_id": self.test_user_id,
                "goal": "Build a REST API with user authentication",
                "available_time_minutes": 120,
                "goal_deadline": "2026-02-15"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert len(data["tasks"]) > 0
        assert data["goal"] == "Build a REST API with user authentication"
        assert "personalized_tip" in data
    
    def test_chunk_goal_insufficient_time(self):
        """Test goal chunking with insufficient time."""
        # Valid request with very little time should still return tasks
        response = client.post(
            "/planner/chunk",
            json={
                "user_id": self.test_user_id,
                "goal": "Learn Python basics",
                "available_time_minutes": 5
            }
        )
        
        assert response.status_code == 200
        assert response.json()["success"] is True
    
    def test_chunk_goal_for_nonexistent_user(self):
        """Test goal chunking for non-existent user."""
        response = client.post(
            "/planner/chunk",
            json={
                "user_id": "nonexistent_user",
                "goal": "Learn something",
                "available_time_minutes": 60
            }
        )
        
        assert response.status_code == 404
    
    def test_get_user_goals(self):
        """Test retrieving user's goals."""
        # First chunk a goal
        client.post(
            "/planner/chunk",
            json={
                "user_id": self.test_user_id,
                "goal": "Write unit tests",
                "available_time_minutes": 90
            }
        )
        
        # Then retrieve
        response = client.get(f"/planner/goals/{self.test_user_id}")
        assert response.status_code == 200
        assert response.json()["total_goals"] >= 1


class TestNotificationEndpoints:
    """Tests for news and motivation endpoints."""
    
    def setup_method(self):
        """Setup: Create a test user before each test."""
        self.test_user_id = "notification_test_user"
        client.post(
            "/profile/onboard/day-role",
            json={
                "user_id": self.test_user_id,
                "name": "Test Notification User",
                "email": "notif@example.com",
                "job_title": "AI Engineer",
                "seniority_level": "Senior",
                "main_skills": ["Python", "ML"],
                "career_goals": ["AI", "Machine Learning"],
                "hours_available": 50
            }
        )
    
    def test_get_news_bulletin(self):
        """Test news bulletin delivery."""
        response = client.get(f"/notifications/news/{self.test_user_id}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "AI" in data["user_interests"] or "Machine Learning" in data["user_interests"]
        assert len(data["news_items"]) > 0
    
    def test_news_for_nonexistent_user(self):
        """Test news request for non-existent user."""
        response = client.get("/notifications/news/nonexistent_user")
        assert response.status_code == 404
    
    def test_send_motivational_nudge(self):
        """Test motivational nudge generation."""
        response = client.post(
            "/notifications/nudge",
            json={
                "user_id": self.test_user_id,
                "task_title": "Complete system design document",
                "career_goal": "Become a Principal Engineer",
                "reason_skipped": "Ran out of time"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert len(data["nudge_message"]) > 0
        assert "email_subject" in data
    
    def test_nudge_for_nonexistent_user(self):
        """Test nudge for non-existent user."""
        response = client.post(
            "/notifications/nudge",
            json={
                "user_id": "nonexistent_user",
                "task_title": "Some task",
                "career_goal": "Some goal"
            }
        )
        
        assert response.status_code == 404


class TestDataValidation:
    """Tests for Pydantic data validation."""
    
    def test_invalid_resume_upload(self):
        """Test validation for invalid resume upload."""
        response = client.post(
            "/profile/onboard/resume",
            json={
                "user_id": "test_user",
                # Missing required fields
                "name": "Test"
            }
        )
        
        assert response.status_code == 422  # Validation error
    
    def test_invalid_goal_chunking_request(self):
        """Test validation for invalid goal request."""
        response = client.post(
            "/planner/chunk",
            json={
                "user_id": "test_user",
                "goal": "Test goal",
                "available_time_minutes": -10  # Invalid: negative time
            }
        )
        
        assert response.status_code == 422  # Validation error


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
