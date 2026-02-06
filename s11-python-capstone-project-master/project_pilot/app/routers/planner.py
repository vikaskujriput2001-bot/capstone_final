"""
Planner Router for goal chunking and task management.
Handles goal breakdown and micro-task generation.
"""
import logging
import uuid
from fastapi import APIRouter, HTTPException, status
from app.models.goal_schema import (
    GoalChunkingRequest, GoalChunkingResponse, MicroTask, TaskUpdateRequest
)
from app.services.chunking_service import ChunkingService
from app.routers.profile import user_profiles

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/planner", tags=["Planner"])

# In-memory storage
user_goals = {}  # user_id -> list of goals
chunking_service = ChunkingService()


@router.post("/chunk", response_model=GoalChunkingResponse)
async def chunk_goal(request: GoalChunkingRequest) -> GoalChunkingResponse:
    """
    Break down a goal into time-boxed micro-tasks.
    Complexity and detail level adapt based on user seniority.
    
    Args:
        request: Goal chunking request with goal and available time
        
    Returns:
        GoalChunkingResponse with micro-tasks
    """
    try:
        # Verify user exists
        if request.user_id not in user_profiles:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User {request.user_id} not found. Please onboard first."
            )
        
        user_profile = user_profiles[request.user_id]
        
        # Chunk goal using AI service
        micro_tasks = await chunking_service.chunk_goal(
            goal=request.goal,
            available_time_minutes=request.available_time_minutes,
            user_role=user_profile.role,
            goal_deadline=request.goal_deadline
        )
        
        # Calculate total estimated time
        total_time = sum(task.duration_minutes for task in micro_tasks)
        
        # Get personalized tip
        personalized_tip = chunking_service.get_personalized_tip(request.goal, user_profile.role)
        
        # Store goals for tracking
        if request.user_id not in user_goals:
            user_goals[request.user_id] = []
        
        goal_record = {
            "goal_id": str(uuid.uuid4()),
            "goal": request.goal,
            "tasks": micro_tasks,
            "available_time": request.available_time_minutes,
            "total_estimated_time": total_time,
            "created_at": __import__("datetime").datetime.utcnow().isoformat()
        }
        user_goals[request.user_id].append(goal_record)
        
        logger.info(f"Goal chunked for user {request.user_id}: {request.goal}")
        
        llm_raw = getattr(chunking_service, 'last_llm_response', None)
        return GoalChunkingResponse(
            success=True,
            goal=request.goal,
            available_time=request.available_time_minutes,
            total_estimated_time=total_time,
            tasks=micro_tasks,
            message=f"Goal broken down into {len(micro_tasks)} tasks totaling {total_time} minutes",
            personalized_tip=personalized_tip,
            llm_raw=llm_raw
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Goal chunking error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to chunk goal: {str(e)}"
        )


@router.get("/goals/{user_id}")
async def get_user_goals(user_id: str) -> dict:
    """
    Retrieve all goals and tasks for a user.
    
    Args:
        user_id: User ID
        
    Returns:
        Dictionary with all goals and tasks
    """
    if user_id not in user_profiles:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User {user_id} not found"
        )
    
    goals = user_goals.get(user_id, [])
    
    return {
        "user_id": user_id,
        "total_goals": len(goals),
        "goals": goals
    }


@router.post("/details")
async def get_goal_details(request: GoalChunkingRequest) -> dict:
    """
    Initial endpoint to get detailed task breakdown (client calls this first).
    Returns the list of micro-tasks (possibly a subset) to show progress and details.
    """
    if request.user_id not in user_profiles:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User {request.user_id} not found"
        )

    user_profile = user_profiles[request.user_id]
    micro_tasks = await chunking_service.chunk_goal(
        goal=request.goal,
        available_time_minutes=request.available_time_minutes,
        user_role=user_profile.role,
        goal_deadline=request.goal_deadline
    )

    # Return detailed tasks so client can render them first
    return {
        "success": True,
        "goal": request.goal,
        "tasks": micro_tasks,
        "message": f"Returned {len(micro_tasks)} detailed tasks for preview"
    }


@router.post("/goalinfo")
async def get_goal_info(request: GoalChunkingRequest) -> dict:
    """
    Follow-up endpoint that returns meta information about the goal after details view.
    Useful to call after `/details` to enrich the UI with totals and personalized tips.
    """
    if request.user_id not in user_profiles:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User {request.user_id} not found"
        )

    user_profile = user_profiles[request.user_id]
    micro_tasks = await chunking_service.chunk_goal(
        goal=request.goal,
        available_time_minutes=request.available_time_minutes,
        user_role=user_profile.role,
        goal_deadline=request.goal_deadline
    )

    total_time = sum(task.duration_minutes for task in micro_tasks)
    personalized_tip = chunking_service.get_personalized_tip(request.goal, user_profile.role)

    return {
        "success": True,
        "goal": request.goal,
        "total_estimated_time": total_time,
        "num_tasks": len(micro_tasks),
        "personalized_tip": personalized_tip
    }


@router.post("/task/update")
async def update_task_status(request: TaskUpdateRequest) -> dict:
    """
    Update the status of a task.
    
    Args:
        request: Task update request with task_id and new status
        
    Returns:
        Success confirmation
    """
    try:
        # Search for task across all users
        found = False
        for user_id, goals in user_goals.items():
            for goal in goals:
                for task in goal["tasks"]:
                    if task.task_id == request.task_id:
                        task.status = request.status
                        if request.notes:
                            task.description += f"\n\nNotes: {request.notes}"
                        found = True
                        logger.info(f"Task {request.task_id} updated to {request.status}")
                        return {
                            "success": True,
                            "message": f"Task updated to {request.status}",
                            "task_id": request.task_id
                        }
        
        if not found:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Task {request.task_id} not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Task update error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update task: {str(e)}"
        )


@router.get("/task/{task_id}")
async def get_task_details(task_id: str) -> MicroTask:
    """
    Get detailed information about a specific task.
    
    Args:
        task_id: Task ID
        
    Returns:
        MicroTask object with full details
    """
    # Search for task
    for user_id, goals in user_goals.items():
        for goal in goals:
            for task in goal["tasks"]:
                if task.task_id == task_id:
                    return task
    
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Task {task_id} not found"
    )
