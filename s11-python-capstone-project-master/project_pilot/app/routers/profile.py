"""
Profile Router for user onboarding and identity management.
Handles resume uploads and day role questionnaires.
"""
import logging
import io
from datetime import datetime
from fastapi import APIRouter, HTTPException, status, UploadFile, File, Form
from pypdf import PdfReader
from app.models.user_schema import (
    UserProfile, ResumeUploadRequest, DayRoleRequest, OnboardingResponse, UserRole
)
from app.services.resume_service import ResumeService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/profile", tags=["Profile"])

# In-memory storage (for MVP)
user_profiles = {}

resume_service = ResumeService()


@router.post("/onboard/resume/file", response_model=OnboardingResponse)
async def onboard_with_resume_file(
    name: str = Form(...),
    email: str = Form(...),
    file: UploadFile = File(...),
    hours_available: int = Form(default=40)
) -> OnboardingResponse:
    """
    Onboard user by uploading a PDF resume file.
    
    Args:
        name: User's full name
        email: User's email address
        file: PDF resume file to upload
        hours_available: Hours available per week
        
    Returns:
        OnboardingResponse with created user profile
    """
    try:
        # Validate file type
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only PDF files are supported. Please upload a PDF resume."
            )
        
        # Read and parse PDF
        contents = await file.read()
        pdf_reader = PdfReader(io.BytesIO(contents))
        
        # Extract text from all pages
        resume_text = ""
        for page_num, page in enumerate(pdf_reader.pages):
            text = page.extract_text()
            if text:
                resume_text += f"--- Page {page_num + 1} ---\n{text}\n\n"
        
        if not resume_text.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Could not extract text from PDF. Please ensure the PDF is not encrypted or scanned."
            )
        
        # Generate user ID
        import uuid
        user_id = str(uuid.uuid4())[:8]
        
        # Parse resume to extract role information
        user_role = await resume_service.parse_resume(resume_text)
        
        # Create user profile
        user_profile = UserProfile(
            user_id=user_id,
            name=name,
            email=email,
            role=user_role,
            resume_text=resume_text,
            available_hours_per_week=hours_available,
            created_at=datetime.utcnow().isoformat(),
            updated_at=datetime.utcnow().isoformat()
        )
        
        # Store in memory
        user_profiles[user_id] = user_profile
        
        logger.info(f"User {user_id} onboarded via PDF resume upload")
        
        return OnboardingResponse(
            success=True,
            message=f"Welcome {name}! Your profile has been created based on your resume PDF.",
            user_profile=user_profile
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"PDF resume upload error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to process resume PDF: {str(e)}"
        )


@router.post("/onboard/resume", response_model=OnboardingResponse)
async def onboard_with_resume(request: ResumeUploadRequest) -> OnboardingResponse:
    """
    Onboard user by uploading and parsing resume.
    
    Args:
        request: Resume upload request with user info and resume text
        
    Returns:
        OnboardingResponse with created user profile
    """
    try:
        # Parse resume to extract role information
        user_role = await resume_service.parse_resume(request.resume_text)
        
        # Create user profile
        user_profile = UserProfile(
            user_id=request.user_id,
            name=request.name,
            email=request.email,
            role=user_role,
            resume_text=request.resume_text,
            created_at=datetime.utcnow().isoformat(),
            updated_at=datetime.utcnow().isoformat()
        )
        
        # Store in memory
        user_profiles[request.user_id] = user_profile
        
        logger.info(f"User {request.user_id} onboarded via resume")
        
        return OnboardingResponse(
            success=True,
            message=f"Welcome {request.name}! Your profile has been created based on your resume.",
            user_profile=user_profile
        )
    except Exception as e:
        logger.error(f"Resume onboarding error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to process resume: {str(e)}"
        )


@router.post("/onboard/day-role", response_model=OnboardingResponse)
async def onboard_with_day_role(request: DayRoleRequest) -> OnboardingResponse:
    """
    Onboard user via day role questionnaire.
    
    Args:
        request: Day role questionnaire responses
        
    Returns:
        OnboardingResponse with created user profile
    """
    try:
        # Create user role from questionnaire
        user_role = UserRole(
            seniority_level=request.seniority_level,
            top_skills=request.main_skills,
            career_interests=request.career_goals,
            job_title=request.job_title,
            industry="Technology"  # Default industry
        )
        
        # Create user profile
        user_profile = UserProfile(
            user_id=request.user_id,
            name=request.name,
            email=request.email,
            role=user_role,
            day_role_answers={
                "job_title": request.job_title,
                "seniority_level": request.seniority_level,
                "main_skills": request.main_skills,
                "career_goals": request.career_goals,
                "hours_available": request.hours_available
            },
            available_hours_per_week=request.hours_available,
            created_at=datetime.utcnow().isoformat(),
            updated_at=datetime.utcnow().isoformat()
        )
        
        # Store in memory
        user_profiles[request.user_id] = user_profile
        
        logger.info(f"User {request.user_id} onboarded via day role questionnaire")
        
        return OnboardingResponse(
            success=True,
            message=f"Great to meet you, {request.name}! Your profile is ready to help you stay productive.",
            user_profile=user_profile
        )
    except Exception as e:
        logger.error(f"Day role onboarding error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to create profile: {str(e)}"
        )


@router.get("/get/{user_id}", response_model=UserProfile)
async def get_user_profile(user_id: str) -> UserProfile:
    """
    Retrieve user profile by ID.
    
    Args:
        user_id: User ID
        
    Returns:
        UserProfile object
    """
    if user_id not in user_profiles:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User {user_id} not found"
        )
    
    return user_profiles[user_id]


@router.put("/update/{user_id}", response_model=UserProfile)
async def update_user_profile(user_id: str, profile_update: dict) -> UserProfile:
    """
    Update user profile information.
    
    Args:
        user_id: User ID
        profile_update: Dictionary of fields to update
        
    Returns:
        Updated UserProfile object
    """
    if user_id not in user_profiles:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User {user_id} not found"
        )
    
    profile = user_profiles[user_id]
    
    # Update allowed fields
    if "energy_level" in profile_update:
        profile.energy_level = profile_update["energy_level"]
    if "available_hours_per_week" in profile_update:
        profile.available_hours_per_week = profile_update["available_hours_per_week"]
    if "timezone" in profile_update:
        profile.timezone = profile_update["timezone"]
    
    profile.updated_at = datetime.utcnow().isoformat()
    
    logger.info(f"User {user_id} profile updated")
    
    return profile


@router.delete("/delete/{user_id}")
async def delete_user_profile(user_id: str) -> dict:
    """
    Delete user profile.
    
    Args:
        user_id: User ID to delete
        
    Returns:
        Success confirmation
    """
    if user_id not in user_profiles:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User {user_id} not found"
        )
    
    del user_profiles[user_id]
    logger.info(f"User {user_id} profile deleted")
    
    return {"success": True, "message": f"User {user_id} deleted"}
