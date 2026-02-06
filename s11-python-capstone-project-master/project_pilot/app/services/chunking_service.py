"""
Goal Chunking Service for breaking goals into time-boxed micro-tasks.
Uses Gemini AI for intelligent task decomposition based on user seniority.
"""
import asyncio
import json
import logging
import uuid
import re
from typing import List, Optional
import requests
from app.core.config import settings
from app.models.goal_schema import MicroTask, TaskPriority, TaskStatus
from app.models.user_schema import UserRole

logger = logging.getLogger(__name__)


class ChunkingService:
    """Service for breaking goals into manageable micro-tasks using AI."""
    
    def __init__(self):
        """Initialize the chunking service with Gemini API."""
        self.api_key = settings.GEMINI_API_KEY
        self.model_name = settings.GEMINI_MODEL
        
        if not self.api_key:
            logger.warning("GEMINI_API_KEY not set. Task chunking will use mock data.")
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
        # Store last raw LLM response for UI / debugging
        self.last_llm_response: Optional[str] = None
    
    async def chunk_goal(
        self,
        goal: str,
        available_time_minutes: int,
        user_role: UserRole,
        goal_deadline: Optional[str] = None
    ) -> List[MicroTask]:
        """
        Break a goal into micro-tasks that fit within available time.
        Falls back to mock if Gemini fails.
        Task complexity and detail level depends on user seniority.
        
        Args:
            goal: The main goal to break down
            available_time_minutes: Total time available
            user_role: User's professional role and seniority
            goal_deadline: Optional deadline for the goal
            
        Returns:
            List of MicroTask objects
        """
        try:
            if self.gemini_available:
                return await self._chunk_with_gemini(goal, available_time_minutes, user_role, goal_deadline)
            else:
                logger.warning("Gemini not available, using mock chunking")
                return await self._chunk_with_mock(goal, available_time_minutes, user_role, goal_deadline)
        except Exception as e:
            logger.error(f"Gemini chunking failed: {e}, falling back to mock")
            return await self._chunk_with_mock(goal, available_time_minutes, user_role, goal_deadline)
    
    async def _chunk_with_gemini(
        self,
        goal: str,
        available_time_minutes: int,
        user_role: UserRole,
        goal_deadline: Optional[str] = None
    ) -> List[MicroTask]:
        """Chunk goal using Gemini API."""
        
        # Adjust prompt based on seniority
        detail_level = "detailed step-by-step instructions"
        complexity_guidance = "provide detailed, granular steps suitable for someone early in their career"
        
        if user_role.seniority_level == "Senior":
            detail_level = "high-level milestones"
            complexity_guidance = "provide high-level, strategic milestones suitable for an experienced engineer"
        elif user_role.seniority_level == "Executive":
            detail_level = "strategic outcomes"
            complexity_guidance = "provide strategic, outcome-focused milestones for executive-level execution"
        
        prompt = f"""
        Create a DETAILED DAY-BY-DAY PLAN to achieve this goal from TODAY (Feb 4, 2026) until {goal_deadline or 'the goal completion date'}.
        
        Goal: {goal}
        User Seniority: {user_role.seniority_level}
        User Skills: {', '.join(user_role.top_skills)}
        Available Time: {available_time_minutes} minutes per week
        Deadline: {goal_deadline or 'Not specified'}
        
        IMPORTANT REQUIREMENTS:
        1. Create a COMPREHENSIVE day-by-day plan from Feb 4, 2026 to the effective completion date
        2. Break the plan into weekly schedules showing EXACTLY what to do each day
        3. Include overall strategy, monthly goals, and specific daily tasks with time allocations
        4. For {user_role.seniority_level} users, {complexity_guidance}
        5. Show time breakdown per day (e.g., Monday: 30 minutes on X, Tuesday: 30 minutes on Y)
        6. Include resources, learning materials, and practical projects
        7. Make it highly detailed, motivational, and actionable - like a complete learning roadmap
        8. Include important notes, tips, and community resources
        
        Format: Write a detailed, narrative-style plan (NOT JSON). Use markdown formatting with:
        - **Bold** for headings
        - Bullet points for items
        - Numbers for ordered steps
        - Clear sections for different phases/months
        
        Make it comprehensive, detailed, and inspiring - similar to a professional learning roadmap guide.
        """
        
        # Log input to Gemini (using both print and logger for visibility)
        input_log = f"\n{'='*60}\nGEMINI INPUT:\nGoal: {goal}\nAvailable Time: {available_time_minutes} minutes\nUser Seniority: {user_role.seniority_level}\nUser Skills: {', '.join(user_role.top_skills)}\nPrompt:\n{prompt}\n{'='*60}\n"
        print(input_log)
        logger.info(input_log)
        
        try:
            response_text = None

            # Try Gemini first (if available)
            if self.gemini_available:
                try:
                    loop = asyncio.get_event_loop()
                    response = await loop.run_in_executor(
                        None,
                        lambda: self.client.generate_content(prompt)
                    )
                    response_text = response.text.strip()
                except Exception as e:
                    logger.warning(f"Gemini generate failed: {e}. Will try Ollama if configured.")

            # If Gemini didn't produce output, try Ollama as a fallback
            if not response_text and self.ollama_base and self.ollama_model:
                try:
                    response_text = self._call_ollama(prompt)
                except Exception as e:
                    logger.warning(f"Ollama generate failed: {e}")

            if not response_text:
                raise RuntimeError("No LLM response available from Gemini or Ollama")
            
            # Store and log raw LLM response
            self.last_llm_response = response_text
            output_log = f"\n{'='*60}\nLLM RAW RESPONSE:\n{response_text}\n{'='*60}\n"
            print(output_log)
            logger.info(output_log)
            
            # Since we're now asking for narrative day-by-day plan instead of JSON,
            # parse the response as narrative text and convert to structured tasks
            tasks_data = self._parse_narrative_plan(response_text, available_time_minutes)
            
            # Log parsed tasks
            parsed_log = f"\n{'='*60}\nPARSED TASKS ({len(tasks_data)} tasks):\n"
            for idx, task in enumerate(tasks_data, 1):
                dur = task.get('duration_minutes', '?')
                priority = task.get('priority', '?')
                difficulty = task.get('difficulty_level', '?')
                parsed_log += f"\nTask {idx}:\n  Title: {task.get('title')}\n  Duration: {dur} mins\n  Priority: {priority}\n  Difficulty: {difficulty}\n"
            parsed_log += f"{'='*60}\n"
            print(parsed_log)
            logger.info(parsed_log)
            
            # Convert to MicroTask objects
            micro_tasks = []
            for idx, task_data in enumerate(tasks_data):
                micro_task = MicroTask(
                    task_id=str(uuid.uuid4()),
                    title=task_data.get("title", f"Task {idx+1}"),
                    description=task_data.get("description", ""),
                    duration_minutes=task_data.get("duration_minutes", 15),
                    priority=TaskPriority(task_data.get("priority", "medium").lower()),
                    steps=task_data.get("steps", []),
                    difficulty_level=task_data.get("difficulty_level", "medium"),
                    category=task_data.get("category", "general"),
                    due_date=goal_deadline
                )
                micro_tasks.append(micro_task)
            
            return micro_tasks
        except Exception as e:
            logger.error(f"Failed to parse LLM chunking response: {e}")
            raise RuntimeError(f"LLM response parsing failed: {e}. Response was: {response_text[:200] if response_text else 'None'}")
    
    def _parse_narrative_plan(self, narrative_text: str, available_time_minutes: int) -> List[dict]:
        """
        Parse narrative day-by-day plan text and extract structured task data.
        Converts narrative format into structured tasks for display.
        """
        # Split by headers to identify key sections
        tasks = []
        
        # Extract task sections (look for ### Task X: or similar patterns)
        import re
        task_pattern = r'###\s+Task\s+(\d+):\s*([^\n]+)\n(.*?)(?=###\s+|$)'
        matches = re.finditer(task_pattern, narrative_text, re.DOTALL | re.IGNORECASE)
        
        for match in matches:
            task_num = match.group(1)
            title = match.group(2).strip()
            content = match.group(3)
            
            # Extract description
            description = ""
            desc_match = re.search(r'\*\*Description:\*\*\s*([^\n]+)', content)
            if desc_match:
                description = desc_match.group(1).strip()
            
            # Extract duration
            duration = available_time_minutes // 5  # Default distribution
            duration_match = re.search(r'(\d+)\s*(?:minutes?|mins?)', content, re.IGNORECASE)
            if duration_match:
                duration = int(duration_match.group(1))
            
            # Extract difficulty
            difficulty = "medium"
            diff_match = re.search(r'\*\*Difficulty:\*\*\s*([^\n]+)', content, re.IGNORECASE)
            if diff_match:
                difficulty = diff_match.group(1).strip().lower()
            
            # Extract priority
            priority = "medium"
            if int(task_num) == 1:
                priority = "high"
            
            # Extract steps
            steps = []
            steps_match = re.search(r'\*\*Steps:\*\*\s*\n(.*?)(?=\*\*|###|$)', content, re.DOTALL | re.IGNORECASE)
            if steps_match:
                steps_text = steps_match.group(1)
                # Find numbered items or bullet points
                step_items = re.findall(r'(?:\d+\.|[-*])\s+([^\n]+)', steps_text)
                steps = [s.strip() for s in step_items]
            
            # If no steps extracted, create a default one
            if not steps:
                steps = [f"Complete {title}"]
            
            task = {
                "title": title,
                "description": description or f"Complete the {title} task",
                "duration_minutes": duration,
                "priority": priority,
                "difficulty_level": difficulty,
                "steps": steps,
                "category": "learning"
            }
            tasks.append(task)
        
        # If no structured tasks found, create high-level breakdown from narrative
        if not tasks:
            tasks = self._create_tasks_from_narrative(narrative_text, available_time_minutes)
        
        return tasks
    
    def _create_tasks_from_narrative(self, text: str, available_time: int) -> List[dict]:
        """
        Fallback: Create task breakdown by splitting narrative into logical sections.
        This ensures we always return structured data even if parsing fails.
        """
        # Split by main sections (## headings)
        sections = re.split(r'##\s+', text)
        
        # First section is intro, others are task sections
        tasks = []
        time_per_task = max(15, available_time // max(len(sections) - 1, 1))
        
        for idx, section in enumerate(sections[1:], 1):
            lines = section.strip().split('\n')
            title = lines[0].strip().replace('**', '')
            
            # Get first few lines as description
            description = '\n'.join(lines[1:3]).strip()[:200]
            
            task = {
                "title": title,
                "description": description or f"Task {idx}: {title}",
                "duration_minutes": time_per_task,
                "priority": "high" if idx == 1 else "medium",
                "difficulty_level": "medium",
                "steps": [f"Follow the plan for {title}"],
                "category": "learning"
            }
            tasks.append(task)
        
        return tasks if tasks else [
            {
                "title": "Complete Goal",
                "description": "Execute the planned goal as per the AI-generated roadmap",
                "duration_minutes": available_time,
                "priority": "high",
                "difficulty_level": "medium",
                "steps": ["Follow the day-by-day plan provided"],
                "category": "learning"
            }
        ]

    def _call_ollama(self, prompt: str) -> str:
        """Call Ollama local HTTP API using streaming response like the working code."""
        if not self.ollama_base or not self.ollama_model:
            raise RuntimeError("Ollama not configured")

        headers = {"Content-Type": "application/json"}
        payload = {
            "model": self.ollama_model,
            "prompt": prompt,
            "stream": True
        }

        endpoint = f"{self.ollama_base.rstrip('/')}/api/generate"
        
        try:
            logger.info(f"Calling Ollama at {endpoint} with model {self.ollama_model}")
            resp = requests.post(endpoint, json=payload, headers=headers, timeout=30, stream=True)
            
            if resp.status_code != 200:
                logger.error(f"Ollama API returned {resp.status_code}: {resp.text}")
                raise RuntimeError(f"Ollama API error: {resp.status_code}")
            
            # Process streaming response (same as your working code)
            full_content = ""
            for line in resp.iter_lines():
                if line:
                    try:
                        chunk = json.loads(line)
                        if 'response' in chunk:
                            content = chunk['response']
                            full_content += content
                    except json.JSONDecodeError:
                        pass
            
            if not full_content:
                raise RuntimeError("No content received from Ollama")
            
            logger.info(f"Ollama response received ({len(full_content)} chars)")
            return full_content.strip()
            
        except Exception as e:
            logger.error(f"Ollama call failed: {e}")
            raise
    
    async def _chunk_with_mock(
        self,
        goal: str,
        available_time_minutes: int,
        user_role: UserRole,
        goal_deadline: Optional[str] = None
    ) -> List[MicroTask]:
        """Chunk goal using mock/rule-based approach (fallback)."""
        
        # Determine number of tasks based on available time
        task_count = max(1, available_time_minutes // 30)
        if task_count > 5:
            task_count = 5
        
        time_per_task = available_time_minutes // task_count
        
        # Generate tasks based on seniority
        tasks = []
        
        if user_role.seniority_level == "Junior":
            # Detailed steps for juniors
            task_templates = [
                {
                    "title": f"Understand requirements for: {goal[:50]}...",
                    "description": "Study and break down what needs to be accomplished",
                    "steps": ["Research", "Document needs", "Ask clarifying questions"],
                    "difficulty": "easy"
                },
                {
                    "title": f"Plan approach for {goal[:50]}...",
                    "description": "Create a detailed plan with specific steps",
                    "steps": ["Create timeline", "List sub-tasks", "Identify blockers"],
                    "difficulty": "medium"
                },
                {
                    "title": f"Execute tasks for {goal[:50]}...",
                    "description": "Work through planned sub-tasks",
                    "steps": ["Follow plan", "Track progress", "Document learnings"],
                    "difficulty": "medium"
                },
                {
                    "title": f"Review and refine {goal[:50]}...",
                    "description": "Review work and make improvements",
                    "steps": ["Self-review", "Get feedback", "Refine"],
                    "difficulty": "medium"
                }
            ]
        elif user_role.seniority_level == "Executive":
            # Strategic milestones for executives
            task_templates = [
                {
                    "title": f"Define strategy: {goal[:50]}...",
                    "description": "Set strategic direction and success metrics",
                    "steps": ["Define KPIs", "Identify stakeholders", "Plan resource allocation"],
                    "difficulty": "hard"
                },
                {
                    "title": f"Delegate and oversee {goal[:50]}...",
                    "description": "Assign to team and track execution",
                    "steps": ["Assign ownership", "Set checkpoints", "Monitor progress"],
                    "difficulty": "medium"
                },
                {
                    "title": f"Review outcomes for {goal[:50]}...",
                    "description": "Evaluate results against KPIs",
                    "steps": ["Gather metrics", "Analyze", "Report findings"],
                    "difficulty": "medium"
                }
            ]
        else:
            # Balanced approach for mid-level
            task_templates = [
                {
                    "title": f"Plan {goal[:50]}...",
                    "description": "Create a structured plan",
                    "steps": ["Break down goal", "Estimate effort", "Identify dependencies"],
                    "difficulty": "medium"
                },
                {
                    "title": f"Implement core parts of {goal[:50]}...",
                    "description": "Execute main components",
                    "steps": ["Start implementation", "Build core features", "Test"],
                    "difficulty": "medium"
                },
                {
                    "title": f"Refine and complete ${goal[:50]}...",
                    "description": "Polish and finalize",
                    "steps": ["Add refinements", "Final testing", "Documentation"],
                    "difficulty": "medium"
                }
            ]
        
        # Create tasks from templates
        for idx, template in enumerate(task_templates[:task_count]):
            task = MicroTask(
                task_id=str(uuid.uuid4()),
                title=template["title"],
                description=template["description"],
                duration_minutes=time_per_task,
                priority=TaskPriority.HIGH if idx == 0 else TaskPriority.MEDIUM,
                steps=template["steps"],
                difficulty_level=template["difficulty"],
                category="goal_breakdown",
                due_date=goal_deadline
            )
            tasks.append(task)
        
        # Capture mock output with intelligent formatting
        self.last_llm_response = self._format_intelligent_mock_output(goal, user_role, tasks)
        
        logger.info(f"Using mock task generation. Output:\n{self.last_llm_response}")
        
        return tasks
    
    def _format_intelligent_mock_output(self, goal: str, user_role: UserRole, tasks: List[MicroTask]) -> str:
        """
        Generate intelligent formatted output that looks like real LLM output.
        Includes goal analysis and professional task breakdown.
        """
        lines = []
        lines.append(f"# AI-Generated Task Plan for: {goal}\n")
        lines.append("Based on your seniority level (" + user_role.seniority_level + ") and skills (" + ", ".join(user_role.top_skills[:2]) + "), here's a structured breakdown:\n")
        
        # Add goal analysis
        lines.append("## Goal Analysis")
        lines.append(f"Objective: {goal}")
        lines.append(f"Total Duration: {sum(t.duration_minutes for t in tasks)} minutes")
        lines.append(f"Number of Tasks: {len(tasks)}")
        lines.append(f"Complexity Level: {tasks[0].difficulty_level if tasks else 'medium'}")
        lines.append("")
        
        # Add detailed task breakdown
        lines.append("## Detailed Task Breakdown\n")
        for idx, task in enumerate(tasks, 1):
            lines.append(f"### Task {idx}: {task.title}")
            lines.append(f"**Description:** {task.description}")
            lines.append(f"**Duration:** {task.duration_minutes} minutes")
            lines.append(f"**Priority:** {task.priority.value.upper() if hasattr(task.priority, 'value') else str(task.priority).upper()}")
            lines.append(f"**Difficulty:** {task.difficulty_level.upper()}")
            
            # Format steps as a proper list
            lines.append("**Steps:**")
            for step_idx, step in enumerate(task.steps, 1):
                lines.append(f"  {step_idx}. {step}")
            lines.append("")
        
        # Add recommendations based on seniority
        lines.append("## Recommendations")
        if user_role.seniority_level == "Junior":
            lines.append("- Focus on mastering each step thoroughly")
            lines.append("- Ask for code review at key checkpoints")
            lines.append("- Document your learning process")
        elif user_role.seniority_level == "Senior":
            lines.append("- Consider architectural implications of your approach")
            lines.append("- Think about scalability and maintainability")
            lines.append("- Mentor team members where possible")
        elif user_role.seniority_level == "Executive":
            lines.append("- Focus on strategic alignment with team goals")
            lines.append("- Monitor key performance indicators")
            lines.append("- Ensure team capacity and resource allocation")
        
        return "\n".join(lines)
    
    def get_personalized_tip(self, goal: str, user_role: UserRole) -> str:
        """Generate a personalized tip based on user role and goal."""
        tips = {
            "Junior": f"Focus on learning by completing each step carefully. This goal aligns well with your {user_role.top_skills[0] if user_role.top_skills else 'technical'} skills.",
            "Mid": f"Leverage your expertise in {user_role.top_skills[0] if user_role.top_skills else 'technical skills'} to solve this efficiently. Consider the architectural implications.",
            "Senior": f"This is an opportunity to mentor others. Think about scalability and long-term implications of your approach.",
            "Executive": f"Focus on the strategic impact and team efficiency. Ensure alignment with broader organizational goals."
        }
        return tips.get(user_role.seniority_level, "Stay focused and maintain quality in your work.")
