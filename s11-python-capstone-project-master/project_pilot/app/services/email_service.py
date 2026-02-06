"""
Email Service for sending motivational nudges and notifications.
Generates personalized supportive messages based on user context.
"""
import asyncio
import logging
from typing import Optional
from app.core.config import settings
from app.models.user_schema import UserProfile

logger = logging.getLogger(__name__)


class EmailService:
    """Service for generating and sending motivational emails."""
    
    def __init__(self):
        """Initialize email service with SMTP configuration."""
        self.smtp_server = settings.SMTP_SERVER
        self.smtp_port = settings.SMTP_PORT
        self.sender_email = settings.SENDER_EMAIL
        self.sender_password = settings.SENDER_PASSWORD
        self.use_real_smtp = bool(self.sender_email and self.sender_password)
    
    async def generate_motivational_nudge(
        self,
        task_title: str,
        career_goal: str,
        user_profile: Optional[UserProfile] = None
    ) -> str:
        """
        Generate a motivational nudge message for a skipped task.
        Falls back to templates if Gemini fails.
        
        Args:
            task_title: Title of the task that was skipped
            career_goal: User's career goal
            user_profile: Optional user profile for personalization
            
        Returns:
            Motivational message text
        """
        try:
            if settings.GEMINI_API_KEY:
                return await self._generate_with_gemini(task_title, career_goal, user_profile)
            else:
                logger.warning("GEMINI_API_KEY not set, using template")
                return await self._generate_with_template(task_title, career_goal, user_profile)
        except Exception as e:
            logger.error(f"Gemini generation failed: {e}, falling back to template")
            return await self._generate_with_template(task_title, career_goal, user_profile)
    
    async def _generate_with_gemini(
        self,
        task_title: str,
        career_goal: str,
        user_profile: Optional[UserProfile] = None
    ) -> str:
        """Generate nudge using Gemini AI."""
        try:
            import google.generativeai as genai
            
            client = genai.GenerativeModel(settings.GEMINI_MODEL)
            
            seniority = user_profile.role.seniority_level if user_profile else "professional"
            
            prompt = f"""
            Generate a short, supportive motivational message (under 50 words) for someone who skipped a task.
            
            Task: {task_title}
            Career Goal: {career_goal}
            User Level: {seniority}
            
            The message should:
            1. Acknowledge the task
            2. Explain why completing it helps achieve the career goal
            3. Be encouraging and supportive
            4. Use appropriate tone for their seniority level
            
            Respond with only the message, no additional text.
            """
            
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                lambda: client.generate_content(prompt)
            )
            
            return response.text.strip()
        except Exception as e:
            logger.error(f"Gemini nudge generation failed: {e}")
            return await self._generate_with_template(task_title, career_goal, user_profile)
    
    async def _generate_with_template(
        self,
        task_title: str,
        career_goal: str,
        user_profile: Optional[UserProfile] = None
    ) -> str:
        """Generate nudge using template-based approach (fallback)."""
        seniority = user_profile.role.seniority_level if user_profile else "professional"
        
        templates = {
            "Junior": f"Hey! This task '{task_title}' is a stepping stone to '{career_goal}'. Every completed task builds your foundation. You've got this! 💪",
            "Mid": f"'{task_title}' directly supports your growth toward '{career_goal}'. Your experience makes you capable—just 20 mins of focus needed!",
            "Senior": f"As a senior, '{task_title}' strengthens your path to '{career_goal}'. Your expertise is your greatest asset. Let's ship it! 🚀",
            "Executive": f"This task aligns with strategic goal '{career_goal}'. Your leadership is key—let's make an impact together. 🎯"
        }
        
        return templates.get(seniority, templates["Mid"])
    
    async def send_email(
        self,
        recipient_email: str,
        subject: str,
        message: str
    ) -> bool:
        """
        Send an email with the motivational message.
        
        Args:
            recipient_email: Recipient's email address
            subject: Email subject line
            message: Email body
            
        Returns:
            True if successful, False otherwise
        """
        if not self.use_real_smtp:
            logger.info(f"Email mode: MOCK. To: {recipient_email}, Subject: {subject}")
            return True
        
        try:
            import smtplib
            from email.mime.text import MIMEText
            from email.mime.multipart import MIMEMultipart
            
            # Create message
            msg = MIMEMultipart()
            msg["From"] = self.sender_email
            msg["To"] = recipient_email
            msg["Subject"] = subject
            
            msg.attach(MIMEText(message, "plain"))
            
            # Send email
            loop = asyncio.get_event_loop()
            
            def send():
                with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                    server.starttls()
                    server.login(self.sender_email, self.sender_password)
                    server.send_message(msg)
            
            await loop.run_in_executor(None, send)
            logger.info(f"Email sent to {recipient_email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email: {e}")
            return False
    
    async def generate_motivational_email(
        self,
        task_title: str,
        career_goal: str,
        user_profile: Optional[UserProfile] = None
    ) -> dict:
        """
        Generate complete motivational email with subject and body.
        
        Args:
            task_title: Title of skipped task
            career_goal: User's career goal
            user_profile: Optional user profile
            
        Returns:
            Dictionary with subject and message
        """
        message = await self.generate_motivational_nudge(task_title, career_goal, user_profile)
        
        subjects = {
            "Junior": f"Quick nudge: {task_title} awaits! 🌟",
            "Mid": f"Let's complete: {task_title}",
            "Senior": f"Quick task: {task_title}",
            "Executive": f"Action item: {task_title}"
        }
        
        seniority = user_profile.role.seniority_level if user_profile else "Mid"
        subject = subjects.get(seniority, f"Reminder: {task_title}")
        
        return {
            "subject": subject,
            "message": message,
            "task_title": task_title
        }
