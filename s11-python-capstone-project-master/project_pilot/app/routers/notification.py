"""
Notification Router for news bulletins and motivational nudges.
Handles news delivery and supportive messaging.
"""
import logging
from fastapi import APIRouter, HTTPException, status
from app.core.config import settings
from app.models.goal_schema import (
    NewsBulletinResponse, MotivationalNudgeRequest, MotivationalNudgeResponse
)
from app.services.news_service import NewsService
from app.services.email_service import EmailService
from app.services.role_service import RoleService
from app.routers.profile import user_profiles

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/notifications", tags=["Notifications"])

news_service = NewsService()
email_service = EmailService()
role_service = RoleService(news_service=news_service)


@router.get("/news/{user_id}", response_model=NewsBulletinResponse)
async def get_news_bulletin(user_id: str) -> NewsBulletinResponse:
    """
    Deliver personalized news bulletin based on user's career goal using LLM.
    
    Args:
        user_id: User ID
        
    Returns:
        NewsBulletinResponse with LLM-curated news items
    """
    try:
        # Verify user exists
        if user_id not in user_profiles:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User {user_id} not found"
            )
        
        user_profile = user_profiles[user_id]
        interests = user_profile.role.career_interests
        
        # Build user context for LLM
        user_context = {
            "seniority": user_profile.role.seniority_level,
            "interests": interests,
            "skills": user_profile.role.top_skills
        }
        
        # Create goal from interests
        goal = f"Advance in {', '.join(interests)}"
        
        # Fetch news using goal-based approach (uses LLM for relevance)
        news_items = await news_service.get_news_for_goal(goal, user_context)
        
        logger.info(f"News bulletin delivered for user {user_id} with {len(news_items)} items")
        
        return NewsBulletinResponse(
            success=True,
            user_interests=interests,
            news_items=news_items,
            message=f"Here are the latest {len(news_items)} articles tailored to your career goal (using LLM)"
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"News bulletin error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch news: {str(e)}"
        )



@router.get("/role-info/{role}")
async def get_role_info(role: str):
    """Return demand score, starter topics, full topic list and related news for a role."""
    try:
        role_info = await role_service.get_role_info(role)

        return {
            "success": True,
            "role": role,
            "demand_score": role_info.get("demand_score"),
            "demand_level": role_info.get("demand_level"),
            "starter_topics": role_info.get("starter_topics"),
            "full_topic_list": role_info.get("full_topic_list"),
            "related_news": [item.model_dump() if hasattr(item, 'model_dump') else item for item in role_info.get("related_news", [])]
        }
    except Exception as e:
        logger.error(f"Role info error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch role info: {str(e)}"
        )


@router.post("/nudge", response_model=MotivationalNudgeResponse)
async def send_motivational_nudge(request: MotivationalNudgeRequest) -> MotivationalNudgeResponse:
    """
    Generate and send a motivational nudge when a task is skipped.
    
    Args:
        request: Motivational nudge request with task and goal info
        
    Returns:
        MotivationalNudgeResponse with nudge message
    """
    try:
        # Verify user exists
        if request.user_id not in user_profiles:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User {request.user_id} not found"
            )
        
        user_profile = user_profiles[request.user_id]
        
        # Generate email with nudge
        email_data = await email_service.generate_motivational_email(
            task_title=request.task_title,
            career_goal=request.career_goal,
            user_profile=user_profile
        )
        
        # Send email (will be mock if not configured)
        await email_service.send_email(
            recipient_email=user_profile.email,
            subject=email_data["subject"],
            message=email_data["message"]
        )
        
        logger.info(f"Motivational nudge sent to user {request.user_id}")
        
        # Determine encouragement level based on seniority
        encouragement_level = {
            "Junior": "high",
            "Mid": "moderate",
            "Senior": "moderate",
            "Executive": "moderate"
        }.get(user_profile.role.seniority_level, "moderate")
        
        return MotivationalNudgeResponse(
            success=True,
            nudge_message=email_data["message"],
            email_subject=email_data["subject"],
            encouragement_level=encouragement_level
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Nudge generation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate nudge: {str(e)}"
        )


@router.post("/nudge/email")
async def send_nudge_email(request: MotivationalNudgeRequest) -> dict:
    """
    Send a motivational nudge via email.
    
    Args:
        request: Motivational nudge request
        
    Returns:
        Success confirmation
    """
    try:
        if request.user_id not in user_profiles:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User {request.user_id} not found"
            )
        
        user_profile = user_profiles[request.user_id]
        
        # Generate and send email
        email_data = await email_service.generate_motivational_email(
            task_title=request.task_title,
            career_goal=request.career_goal,
            user_profile=user_profile
        )
        
        success = await email_service.send_email(
            recipient_email=user_profile.email,
            subject=email_data["subject"],
            message=email_data["message"]
        )
        
        return {
            "success": success,
            "message": "Nudge sent!" if success else "Failed to send nudge",
            "user_email": user_profile.email
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Email send error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to send email: {str(e)}"
        )



@router.post("/send-plan")
async def send_plan_email(payload: dict) -> dict:
    """Send the user's generated plan to their email.

    Expected payload: {"user_id": "user_123", "subject": "...,", "body": "..."}
    """
    try:
        user_id = payload.get("user_id")
        subject = payload.get("subject", "Your Project Pilot Plan")
        body = payload.get("body", "")

        if not user_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="user_id is required")

        if user_id not in user_profiles:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"User {user_id} not found")

        user_profile = user_profiles[user_id]

        # Send email (mock or real depending on SMTP config)
        sent = await email_service.send_email(recipient_email=user_profile.email, subject=subject, message=body)

        return {"success": bool(sent), "message": "Plan emailed" if sent else "Failed to email plan", "user_email": user_profile.email}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Send plan email error: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.post("/email-tasks")
async def email_tasks(payload: dict) -> dict:
    """Email the planned tasks to the user.

    Expected payload: {
        "user_id": "user_123",
        "email": "user@example.com",
        "goal": "Goal title",
        "tasks": [...],
        "plan_text": "Full plan text"
    }
    """
    try:
        user_id = payload.get("user_id")
        email = payload.get("email")
        goal = payload.get("goal", "Your Goal")
        plan_text = payload.get("plan_text", "")

        if not user_id or not email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="user_id and email are required"
            )

        if not plan_text:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="plan_text is required"
            )

        # Send email
        subject = f"Your Project Pilot Plan: {goal}"
        sent = await email_service.send_email(
            recipient_email=email,
            subject=subject,
            message=plan_text
        )

        # Check if email service is configured
        is_configured = bool(settings.SENDER_EMAIL and settings.SENDER_PASSWORD)
        
        if is_configured:
            logger.info(f"Email sent to {email} for user {user_id}")
            return {
                "success": True,
                "message": f"Plan emailed to {email}",
                "user_email": email,
                "mode": "real"
            }
        else:
            # Mock mode - email logged to console
            logger.info(f"[MOCK EMAIL] Plan logged (not sent) to {email} for user {user_id}")
            return {
                "success": True,
                "message": f"✓ Plan ready! In demo mode - configure SMTP to send real emails. Email would be sent to: {email}",
                "user_email": email,
                "mode": "mock",
                "info": "Email service not configured. To enable real emails, set SENDER_EMAIL and SENDER_PASSWORD in .env"
            }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Email tasks error: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to email tasks: {str(e)}"
        )

