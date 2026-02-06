#!/usr/bin/env python
"""Direct test of chunking service logging"""
import asyncio
import sys
sys.path.insert(0, '.')

from app.services.chunking_service import ChunkingService
from app.models.user_schema import UserRole

async def main():
    print("\n" + "="*60)
    print("TESTING CHUNKING SERVICE DIRECTLY")
    print("="*60 + "\n")
    
    service = ChunkingService()
    
    user_role = UserRole(
        seniority_level="Junior",
        top_skills=["Python", "JavaScript"],
        career_interests=["Web Development"]
    )
    
    goal = "Learn FastAPI and build a REST API"
    available_time = 120
    
    print(f"INPUT: Goal='{goal}', Time={available_time}min, Seniority={user_role.seniority_level}")
    print("\nCalling chunking service...\n")
    
    result = await service.chunk_goal(
        goal=goal,
        available_time_minutes=available_time,
        user_role=user_role,
        goal_deadline="2026-02-09"
    )
    
    print(f"\n\nRESULT: Got {len(result)} tasks")
    for idx, task in enumerate(result, 1):
        print(f"\nTask {idx}: {task.title} ({task.duration_minutes}min, {task.priority})")
        print(f"  Steps: {task.steps}")

if __name__ == "__main__":
    asyncio.run(main())
