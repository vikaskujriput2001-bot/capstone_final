# 🎯 Project Pilot - Quick Reference Guide

## 🚀 Get Started in 3 Steps

### Step 1: Navigate to Project
```bash
cd project_pilot
```

### Step 2: Server Already Running ✅
The server is running on `http://localhost:8000`

### Step 3: Explore API
Visit **http://localhost:8000/docs** in your browser

---

## 📖 API Quick Reference

### Profile Endpoints

**Onboard with Questionnaire**
```
POST /profile/onboard/day-role
Content-Type: application/json

{
  "user_id": "user_001",
  "name": "John Doe",
  "email": "john@example.com",
  "job_title": "Senior Engineer",
  "seniority_level": "Senior",
  "main_skills": ["Python", "FastAPI"],
  "career_goals": ["AI", "Backend"],
  "hours_available": 50
}
```

**Onboard with Resume**
```
POST /profile/onboard/resume
Content-Type: application/json

{
  "user_id": "user_001",
  "name": "John Doe",
  "email": "john@example.com",
  "resume_text": "John Doe\nSenior Engineer..."
}
```

**Get Profile**
```
GET /profile/get/user_001
```

**Update Profile**
```
PUT /profile/update/user_001
Content-Type: application/json

{
  "energy_level": "high",
  "timezone": "EST"
}
```

---

### Planner Endpoints

**Break Goal into Tasks**
```
POST /planner/chunk
Content-Type: application/json

{
  "user_id": "user_001",
  "goal": "Build a REST API",
  "available_time_minutes": 120,
  "goal_deadline": "2026-02-15"
}
```

**Get User Goals**
```
GET /planner/goals/user_001
```

**Get Task Details**
```
GET /planner/task/{task_id}
```

**Update Task Status**
```
POST /planner/task/update
Content-Type: application/json

{
  "task_id": "task_001",
  "status": "completed",
  "notes": "Finished ahead of schedule"
}
```

---

### Notification Endpoints

**Get News Bulletin**
```
GET /notifications/news/user_001
```

**Generate Nudge**
```
POST /notifications/nudge
Content-Type: application/json

{
  "user_id": "user_001",
  "task_title": "Design Document",
  "career_goal": "Principal Engineer"
}
```

**Send Nudge Email**
```
POST /notifications/nudge/email
Content-Type: application/json

{
  "user_id": "user_001",
  "task_title": "Design Document",
  "career_goal": "Principal Engineer"
}
```

---

### Utility Endpoints

**API Info**
```
GET /
```

**Health Check**
```
GET /health
```

**Service Status**
```
GET /status
```

---

## 🧪 Running Tests

```bash
cd project_pilot
pytest tests/test_api.py -v
```

Expected output:
```
19 passed in 1.86s ✅
```

---

## 📊 Data Models Quick View

### User Profile
```json
{
  "user_id": "string",
  "name": "string",
  "email": "string",
  "role": {
    "seniority_level": "Junior|Mid|Senior|Executive",
    "top_skills": ["string"],
    "career_interests": ["string"],
    "job_title": "string",
    "industry": "string"
  },
  "energy_level": "low|medium|high"
}
```

### Micro Task
```json
{
  "task_id": "string",
  "title": "string",
  "description": "string",
  "duration_minutes": 15,
  "priority": "low|medium|high|urgent",
  "status": "pending|in_progress|completed|skipped",
  "steps": ["string"],
  "difficulty_level": "easy|medium|hard"
}
```

### News Item
```json
{
  "headline": "string",
  "source": "string",
  "url": "string",
  "relevance_summary": "string",
  "category": "string"
}
```

---

## 🎨 Seniority-Based Behavior

### Goal Chunking Varies by Level

**Junior** → Detailed Step-by-Step
- Many small steps
- Easy difficulty
- Detailed instructions
- Learning-focused

**Mid** → Balanced Approach
- Moderate complexity
- Clear milestones
- Practical steps
- Efficiency-focused

**Senior** → Strategic Overview
- High-level milestones
- Architectural focus
- Leadership opportunities
- Quality-focused

**Executive** → Outcome Oriented
- Strategic goals
- Team delegation
- Resource allocation
- Impact-focused

---

## 🔑 Environment Setup

### Without API Keys (Uses Mock Data)
Just run the server - everything works!

### With Gemini API
1. Get key from: https://aistudio.google.com/
2. Add to `.env`:
   ```
   GEMINI_API_KEY=your_key_here
   ```

### With Email Support
1. Add to `.env`:
   ```
   SENDER_EMAIL=your_email@gmail.com
   SENDER_PASSWORD=your_app_password
   ```

### With News API
1. Get key from: https://newsapi.org/
2. Add to `.env`:
   ```
   NEWS_API_KEY=your_key_here
   ```

---

## 📁 File Guide

| File | Purpose |
|------|---------|
| `app/main.py` | FastAPI application entry point |
| `app/routers/profile.py` | User profile endpoints |
| `app/routers/planner.py` | Goal planning endpoints |
| `app/routers/notification.py` | News & nudge endpoints |
| `app/services/resume_service.py` | Resume parsing (Gemini) |
| `app/services/chunking_service.py` | Goal decomposition |
| `app/services/email_service.py` | Email generation |
| `app/services/news_service.py` | News curation |
| `app/models/user_schema.py` | User Pydantic models |
| `app/models/goal_schema.py` | Goal Pydantic models |
| `tests/test_api.py` | Test suite (19 tests) |
| `README.md` | Full documentation |

---

## 🐛 Troubleshooting

### Server Won't Start
```bash
# Check if port 8000 is in use
netstat -ano | findstr :8000

# Use different port
uvicorn app.main:app --port 8001
```

### Tests Fail
```bash
# Ensure in project_pilot directory
cd project_pilot

# Reinstall dependencies
pip install -r requirements.txt

# Run tests
pytest tests/test_api.py -v
```

### Cannot Connect to API
- Check server is running: http://localhost:8000/health
- Check firewall settings
- Try http://127.0.0.1:8000 instead of localhost

---

## 📈 Response Examples

### Successful Onboarding
```json
{
  "success": true,
  "message": "Profile created successfully!",
  "user_profile": {
    "user_id": "user_001",
    "name": "John Doe",
    "role": {
      "seniority_level": "Senior",
      "top_skills": ["Python", "FastAPI"],
      "career_interests": ["AI", "Backend"]
    }
  }
}
```

### Successful Goal Chunking
```json
{
  "success": true,
  "goal": "Build REST API",
  "available_time": 120,
  "total_estimated_time": 110,
  "tasks": [
    {
      "title": "Set up project",
      "duration_minutes": 20,
      "priority": "high"
    },
    {
      "title": "Implement endpoints",
      "duration_minutes": 60,
      "priority": "high"
    },
    {
      "title": "Add authentication",
      "duration_minutes": 30,
      "priority": "medium"
    }
  ],
  "personalized_tip": "As Senior, focus on scalability"
}
```

---

## 💡 Pro Tips

1. **Use Swagger UI** - Interactive testing at http://localhost:8000/docs
2. **Check Status** - Visit http://localhost:8000/status to see what's enabled
3. **Read Logs** - Server logs show what operations are happening
4. **Test First** - Run `pytest` to verify all endpoints work
5. **Add API Keys** - Enhanced features when keys are configured

---

## 🎯 Common Workflows

### Workflow 1: New User Journey
```
1. POST /profile/onboard/day-role
   → Creates user profile
   
2. POST /planner/chunk
   → Gets personalized tasks
   
3. GET /notifications/news
   → Gets relevant news
```

### Workflow 2: Task Management
```
1. GET /planner/goals/{user_id}
   → See all goals
   
2. GET /planner/task/{task_id}
   → Get task details
   
3. POST /planner/task/update
   → Mark task complete
   
4. POST /notifications/nudge
   → Get encouragement if skipped
```

### Workflow 3: Profile Update
```
1. GET /profile/get/{user_id}
   → Current profile
   
2. PUT /profile/update/{user_id}
   → Update energy/timezone
```

---

## 🚀 Ready to Go!

Everything is set up and running. 

**Next Step**: Visit **http://localhost:8000/docs** to explore the API! 🎉

---

**Questions?** Check:
- README.md for detailed docs
- GETTING_STARTED.md for setup help
- Code comments in app files
- /docs endpoint for API spec

**Happy Coding! 💻✨**
