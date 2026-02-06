"""
User Profile and Schema Models for Project Pilot.
Defines the structure for user identity, roles, and career context.
"""
from typing import List, Optional
from pydantic import BaseModel, Field


class UserRole(BaseModel):
    """Represents the extracted user role from resume."""
    seniority_level: str = Field(..., description="Junior, Mid, Senior, or Executive")
    top_skills: List[str] = Field(default_factory=list, description="Top 3 hard skills")
    career_interests: List[str] = Field(default_factory=list, description="Career interests (e.g., 'AI', 'Finance')")
    job_title: str = Field(default="", description="Current or target job title")
    industry: str = Field(default="", description="Industry or domain")


class UserProfile(BaseModel):
    """Represents a complete user profile with identity and preferences."""
    user_id: str = Field(..., description="Unique user identifier")
    name: str = Field(..., description="User's full name")
    email: str = Field(..., description="User's email address")
    role: UserRole = Field(..., description="User's professional role and context")
    resume_text: Optional[str] = Field(default=None, description="Uploaded resume text")
    day_role_answers: Optional[dict] = Field(default=None, description="Answers from day role questionnaire")
    energy_level: str = Field(default="medium", description="Current energy level: low, medium, high")
    available_hours_per_week: int = Field(default=40, description="Hours available per week")
    timezone: str = Field(default="UTC", description="User's timezone")
    created_at: Optional[str] = Field(default=None, description="Profile creation timestamp")
    updated_at: Optional[str] = Field(default=None, description="Last update timestamp")

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "user_123",
                "name": "John Doe",
                "email": "john@example.com",
                "role": {
                    "seniority_level": "Senior",
                    "top_skills": ["Python", "FastAPI", "Machine Learning"],
                    "career_interests": ["AI", "Backend Development"],
                    "job_title": "Senior Backend Engineer",
                    "industry": "Tech"
                },
                "energy_level": "high",
                "available_hours_per_week": 50,
                "timezone": "EST"
            }
        }


class ResumeUploadRequest(BaseModel):
    """Request model for resume upload."""
    user_id: str = Field(..., description="User ID")
    name: str = Field(..., description="User's full name")
    email: str = Field(..., description="User's email")
    resume_text: str = Field(..., description="Resume content (text)")

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "user_123",
                "name": "Jane Smith",
                "email": "jane@example.com",
                "resume_text": "Jane Smith\n Senior Software Engineer..."
            }
        }


class DayRoleRequest(BaseModel):
    """Request model for day role onboarding questionnaire."""
    user_id: str = Field(..., description="User ID")
    name: str = Field(..., description="User's full name")
    email: str = Field(..., description="User's email")
    job_title: str = Field(..., description="What is your current job title?")
    seniority_level: str = Field(..., description="Junior, Mid, Senior, or Executive")
    main_skills: List[str] = Field(default_factory=list, description="Your main skills")
    career_goals: List[str] = Field(default_factory=list, description="Your career interests")
    hours_available: int = Field(default=40, description="Hours available per week")

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "user_456",
                "name": "Alice Johnson",
                "email": "alice@example.com",
                "job_title": "Data Scientist",
                "seniority_level": "Mid",
                "main_skills": ["Python", "SQL", "Machine Learning"],
                "career_goals": ["AI Research", "Data Science"],
                "hours_available": 45
            }
        }


class OnboardingResponse(BaseModel):
    """Response after successful onboarding."""
    success: bool = Field(True, description="Onboarding success status")
    message: str = Field(..., description="Confirmation message")
    user_profile: UserProfile = Field(..., description="Created user profile")

    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "message": "Profile created successfully!",
                "user_profile": {
                    "user_id": "user_123",
                    "name": "John Doe",
                    "email": "john@example.com",
                    "role": {
                        "seniority_level": "Senior",
                        "top_skills": ["Python", "FastAPI"],
                        "career_interests": ["AI"],
                        "job_title": "Senior Engineer",
                        "industry": "Tech"
                    },
                    "energy_level": "high"
                }
            }
        }
