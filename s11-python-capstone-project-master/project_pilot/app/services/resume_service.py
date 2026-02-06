"""
Resume Parsing Service using Google Gemini AI.
Extracts user role, skills, and career interests from resume text.
"""
import asyncio
import json
import logging
import requests
from typing import Dict, Any, Optional
from app.core.config import settings
from app.models.user_schema import UserRole

logger = logging.getLogger(__name__)


class ResumeService:
    """Service for parsing and extracting information from resumes using Gemini."""
    
    def __init__(self):
        """Initialize the resume service with Gemini API."""
        self.api_key = settings.GEMINI_API_KEY
        self.model_name = settings.GEMINI_MODEL
        
        # Check if Gemini API is available
        if not self.api_key:
            logger.warning("GEMINI_API_KEY not set. Resume parsing will use mock data.")
            self.gemini_available = False
        else:
            try:
                import google.generativeai as genai
                genai.configure(api_key=self.api_key)
                self.client = genai.GenerativeModel(self.model_name)
                self.gemini_available = True
            except ImportError:
                logger.warning("google-generativeai not available. Using mock data.")
                self.gemini_available = False

        # Ollama config (optional fallback)
        self.ollama_base = getattr(settings, "OLLAMA_BASE_URL", None)
        self.ollama_model = getattr(settings, "OLLAMA_MODEL", None)
    
    async def parse_resume(self, resume_text: str) -> UserRole:
        """
        Parse resume text and extract user role information using Gemini.
        Falls back to mock if Gemini fails.
        
        Args:
            resume_text: The raw resume text content
            
        Returns:
            UserRole object with extracted information
        """
        try:
            # Try Gemini first
            if self.gemini_available:
                try:
                    return await self._parse_with_gemini(resume_text)
                except Exception as e:
                    logger.warning(f"Gemini parse failed: {e}. Will try Ollama if configured.")

            # Try Ollama fallback
            if self.ollama_base and self.ollama_model:
                try:
                    return await self._parse_with_ollama(resume_text)
                except Exception as e:
                    logger.warning(f"Ollama parse failed: {e}")

            logger.warning("Using mock parsing as last resort")
            return await self._parse_with_mock(resume_text)
        except Exception as e:
            logger.error(f"Parsing failed: {e}, falling back to mock")
            return await self._parse_with_mock(resume_text)
    
    async def _parse_with_gemini(self, resume_text: str) -> UserRole:
        """Parse resume using actual Gemini API."""
        prompt = f"""
        Analyze this resume and extract the following information in JSON format:
        1. Seniority Level (Junior, Mid, Senior, or Executive)
        2. Top 3 hard skills (technical skills)
        3. Career interests (areas of focus from the resume)
        4. Job title (current or most recent)
        5. Industry (field/domain)
        
        Resume:
        {resume_text}
        
        Respond ONLY with valid JSON, no other text:
        {{
            "seniority_level": "...",
            "top_skills": ["skill1", "skill2", "skill3"],
            "career_interests": ["interest1", "interest2"],
            "job_title": "...",
            "industry": "..."
        }}
        """
        
        try:
            # Try Gemini first
            response_text = None
            if self.gemini_available:
                loop = asyncio.get_event_loop()
                response = await loop.run_in_executor(
                    None,
                    lambda: self.client.generate_content(prompt)
                )
                response_text = response.text.strip()

            # Clean up response if it contains markdown code blocks
            if response_text and "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0].strip()
            elif response_text and "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0].strip()

            # If no valid Gemini output, try Ollama
            if not response_text and self.ollama_base and self.ollama_model:
                try:
                    response_text = self._call_ollama(prompt)
                except Exception as e:
                    logger.warning(f"Ollama call failed: {e}")

            if not response_text:
                raise RuntimeError("No LLM response")

            data = json.loads(response_text)

            return UserRole(
                seniority_level=data.get("seniority_level", "Mid"),
                top_skills=data.get("top_skills", ["Python", "Communication", "Problem-solving"]),
                career_interests=data.get("career_interests", ["Technology"]),
                job_title=data.get("job_title", "Professional"),
                industry=data.get("industry", "Technology")
            )
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response as JSON: {e}")
            return await self._parse_with_mock(resume_text)
        except Exception as e:
            logger.error(f"LLM parsing error: {e}")
            return await self._parse_with_mock(resume_text)

    async def _parse_with_ollama(self, resume_text: str) -> UserRole:
        """Use Ollama HTTP API to parse resume when Gemini unavailable."""
        prompt = f"Parse this resume and return the JSON described previously:\n\n{resume_text}"
        response_text = self._call_ollama(prompt)
        data = json.loads(response_text)
        return UserRole(
            seniority_level=data.get("seniority_level", "Mid"),
            top_skills=data.get("top_skills", ["Python", "Communication", "Problem-solving"]),
            career_interests=data.get("career_interests", ["Technology"]),
            job_title=data.get("job_title", "Professional"),
            industry=data.get("industry", "Technology")
        )

    def _call_ollama(self, prompt: str) -> str:
        if not self.ollama_base or not self.ollama_model:
            raise RuntimeError("Ollama not configured")

        headers = {"Content-Type": "application/json"}
        payload = {"model": self.ollama_model, "prompt": prompt}
        endpoints = [
            f"{self.ollama_base.rstrip('/')}/api/generate",
            f"{self.ollama_base.rstrip('/')}/generate",
        ]

        for ep in endpoints:
            try:
                resp = requests.post(ep, json=payload, headers=headers, timeout=15)
                if resp.status_code != 200:
                    logger.debug(f"Ollama endpoint {ep} returned {resp.status_code}")
                    continue

                try:
                    body = resp.json()
                except Exception:
                    return resp.text

                if isinstance(body, dict):
                    if "result" in body and isinstance(body["result"], str):
                        return body["result"].strip()
                    if "outputs" in body and isinstance(body["outputs"], list):
                        first = body["outputs"][0]
                        if isinstance(first, dict):
                            for k in ("content", "text", "message"):
                                if k in first and isinstance(first[k], str):
                                    return first[k].strip()

                return resp.text.strip()
            except Exception as e:
                logger.debug(f"Ollama call to {ep} failed: {e}")

        raise RuntimeError("All Ollama endpoints failed")
    
    async def _parse_with_mock(self, resume_text: str) -> UserRole:
        """
        Parse resume using mock/rule-based approach (fallback).
        This is used when Gemini API is not available or fails.
        """
        # Simple heuristic-based parsing
        resume_lower = resume_text.lower()
        
        # Determine seniority level
        seniority = "Mid"
        if any(word in resume_lower for word in ["cto", "vp ", "principal", "director", "head of", "chief"]):
            seniority = "Executive"
        elif any(word in resume_lower for word in ["senior", "lead", "architect", "principal"]):
            seniority = "Senior"
        elif any(word in resume_lower for word in ["junior", "entry", "graduate", "intern"]):
            seniority = "Junior"
        
        # Extract top skills (mock)
        common_skills = ["Python", "FastAPI", "Machine Learning", "System Design", "Communication"]
        top_skills = common_skills[:3]
        
        # Extract interests (mock)
        interests = ["Technology", "Innovation", "Software Engineering"]
        if "ai" in resume_lower or "machine learning" in resume_lower:
            interests[0] = "AI & Machine Learning"
        if "backend" in resume_lower:
            interests.append("Backend Development")
        if "data" in resume_lower:
            interests.append("Data Science")
        
        # Extract job title (mock)
        job_title = "Professional"
        if "engineer" in resume_lower:
            job_title = "Software Engineer"
        elif "developer" in resume_lower:
            job_title = "Developer"
        elif "scientist" in resume_lower:
            job_title = "Data Scientist"
        
        # Industry
        industry = "Technology"
        
        return UserRole(
            seniority_level=seniority,
            top_skills=top_skills,
            career_interests=interests,
            job_title=job_title,
            industry=industry
        )
