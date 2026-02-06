"""
Goal, Task, and Planning Models for Project Pilot.
Defines structures for goals, micro-tasks, and planning.
"""
from typing import List, Optional
from pydantic import BaseModel, Field
from enum import Enum


class TaskPriority(str, Enum):
    """Task priority levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class TaskStatus(str, Enum):
    """Task completion status."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    SKIPPED = "skipped"


class MicroTask(BaseModel):
    """Represents a single micro-task or sub-goal."""
    task_id: str = Field(..., description="Unique task identifier")
    title: str = Field(..., description="Task title")
    description: str = Field(..., description="Detailed task description")
    duration_minutes: int = Field(..., description="Estimated duration in minutes")
    priority: TaskPriority = Field(default=TaskPriority.MEDIUM, description="Task priority")
    status: TaskStatus = Field(default=TaskStatus.PENDING, description="Current task status")
    steps: List[str] = Field(default_factory=list, description="Step-by-step instructions")
    difficulty_level: str = Field(default="medium", description="easy, medium, hard")
    category: str = Field(default="general", description="Task category")
    due_date: Optional[str] = Field(default=None, description="Due date (ISO format)")

    class Config:
        json_schema_extra = {
            "example": {
                "task_id": "task_001",
                "title": "Set up FastAPI project structure",
                "description": "Create modular folder structure for the FastAPI app",
                "duration_minutes": 15,
                "priority": "high",
                "status": "pending",
                "steps": [
                    "Create project folder",
                    "Initialize virtual environment",
                    "Create app/routers directory"
                ],
                "difficulty_level": "easy",
                "category": "backend"
            }
        }


class GoalChunkingRequest(BaseModel):
    """Request model for breaking a goal into micro-tasks."""
    user_id: str = Field(..., description="User ID")
    goal: str = Field(..., description="The main goal to break down")
    available_time_minutes: int = Field(..., ge=5, le=1440, description="Available time in minutes (5-1440)")
    goal_deadline: Optional[str] = Field(default=None, description="Goal deadline (ISO format)")
    complexity_hint: Optional[str] = Field(default=None, description="Optional: indicate if goal is simple/complex")

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "user_123",
                "goal": "Build a REST API for user authentication",
                "available_time_minutes": 120,
                "goal_deadline": "2026-02-15",
                "complexity_hint": "complex"
            }
        }


class GoalChunkingResponse(BaseModel):
    """Response with chunked micro-tasks."""
    success: bool = Field(True, description="Chunking success status")
    goal: str = Field(..., description="Original goal")
    available_time: int = Field(..., description="Available time in minutes")
    total_estimated_time: int = Field(..., description="Total estimated time for all tasks")
    tasks: List[MicroTask] = Field(..., description="List of micro-tasks")
    message: str = Field(..., description="Summary message")
    personalized_tip: Optional[str] = Field(default=None, description="AI-generated personalized tip based on user profile")
    llm_raw: Optional[str] = Field(default=None, description="Raw LLM output (if available)")

    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "goal": "Build a REST API",
                "available_time": 120,
                "total_estimated_time": 105,
                "tasks": [
                    {
                        "task_id": "task_1",
                        "title": "Set up project structure",
                        "description": "Initialize FastAPI project",
                        "duration_minutes": 15,
                        "priority": "high",
                        "status": "pending",
                        "steps": ["Create folder", "Init venv"],
                        "difficulty_level": "easy",
                        "category": "setup"
                    }
                ],
                "message": "Goal broken into 3 tasks fitting your 120-minute window",
                "personalized_tip": "As a Senior Engineer, focus on architecture first"
            }
        }


class NewsItem(BaseModel):
    """Represents a news article relevant to user."""
    headline: str = Field(..., description="News headline")
    source: str = Field(..., description="News source")
    url: str = Field(..., description="Link to full article")
    published_date: Optional[str] = Field(default=None, description="Publication date")
    relevance_summary: str = Field(..., description="Why this matters to the user (1 sentence)")
    category: str = Field(..., description="News category (e.g., 'AI', 'Finance')")

    class Config:
        json_schema_extra = {
            "example": {
                "headline": "Major Breakthrough in LLM Reasoning",
                "source": "TechCrunch",
                "url": "https://techcrunch.com/...",
                "published_date": "2026-02-01",
                "relevance_summary": "This directly relates to your goal of mastering AI - understanding new reasoning techniques is crucial for your career growth.",
                "category": "AI"
            }
        }


class NewsBulletinResponse(BaseModel):
    """Response with personalized news bulletin."""
    success: bool = Field(True, description="News fetch success status")
    user_interests: List[str] = Field(..., description="User's career interests")
    news_items: List[NewsItem] = Field(..., description="Curated news articles")
    message: str = Field(..., description="Summary message")

    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "user_interests": ["AI", "Machine Learning"],
                "news_items": [
                    {
                        "headline": "New LLM Framework Released",
                        "source": "ArXiv",
                        "url": "https://arxiv.org/...",
                        "relevance_summary": "Key advancement for AI engineers",
                        "category": "AI"
                    }
                ],
                "message": "Here are 3 news items relevant to your interests"
            }
        }


class MotivationalNudgeRequest(BaseModel):
    """Request for generating a motivational nudge."""
    user_id: str = Field(..., description="User ID")
    task_title: str = Field(..., description="Title of skipped task")
    career_goal: str = Field(..., description="User's career goal")
    reason_skipped: Optional[str] = Field(default=None, description="Why the task was skipped")

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "user_123",
                "task_title": "Complete system design document",
                "career_goal": "Become a Principal Engineer",
                "reason_skipped": "Ran out of time"
            }
        }


class MotivationalNudgeResponse(BaseModel):
    """Response with motivational nudge message."""
    success: bool = Field(True, description="Nudge generation success")
    nudge_message: str = Field(..., description="Supportive nudge message (under 100 words)")
    email_subject: Optional[str] = Field(default=None, description="Email subject line")
    encouragement_level: str = Field(default="moderate", description="low, moderate, high")

    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "nudge_message": "Completing this design doc is a stepping stone to becoming a Principal. Just 20 minutes of focused work gets you 80% there! 💪",
                "email_subject": "Quick nudge: Your system design doc awaits!",
                "encouragement_level": "high"
            }
        }


class TaskUpdateRequest(BaseModel):
    """Request to update task status."""
    task_id: str = Field(..., description="Task ID")
    status: TaskStatus = Field(..., description="New status")
    notes: Optional[str] = Field(default=None, description="Optional notes")

    class Config:
        json_schema_extra = {
            "example": {
                "task_id": "task_001",
                "status": "completed",
                "notes": "Finished ahead of schedule"
            }
        }


class RoleInfoResponse(BaseModel):
    """Response model describing demand and learning topics for a role."""
    success: bool = Field(True, description="Operation success")
    role: str = Field(..., description="Queried role name")
    demand_score: int = Field(..., description="Demand score 0-100")
    demand_level: str = Field(..., description="Low, Medium, High")
    starter_topics: List[str] = Field(default_factory=list, description="Recommended starter topics")
    full_topic_list: List[str] = Field(default_factory=list, description="Complete topic list for the role")
    related_news: List[NewsItem] = Field(default_factory=list, description="Curated related news items")

    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "role": "Backend Engineer",
                "demand_score": 82,
                "demand_level": "High",
                "starter_topics": ["APIs", "Databases", "System Design"],
                "full_topic_list": ["APIs", "Databases", "System Design", "Caching", "Security", "Kubernetes"],
                "related_news": []
            }
        }
