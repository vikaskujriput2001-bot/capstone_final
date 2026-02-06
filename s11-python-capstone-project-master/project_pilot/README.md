# Project Pilot - AI-Driven Productivity Manager

An intelligent, agentic productivity assistant that adapts to your professional identity and provides personalized task planning, real-time guidance, and motivational support.

## 🎯 Features

### 1. **Identity Onboarding**
- Resume parsing with AI (Gemini)
- Day role questionnaire alternative
- Automatic skill and interest extraction
- Profile-based personalization

### 2. **Dynamic Goal Chunking**
- Break complex goals into micro-tasks
- Time-boxed task generation
- Complexity-aware task decomposition (Junior → Detailed, Senior → Strategic)
- Smart effort estimation

### 3. **Smart News Bulletin**
- Personalized industry news delivery
- Career interest-based curation
- AI-generated relevance summaries
- Real or mock news data integration

### 4. **Motivational Nudges**
- Supportive messages for skipped tasks
- Email delivery integration
- Personalized encouragement based on seniority
- Career goal alignment

## 🏗️ Architecture

```
project_pilot/
├── app/
│   ├── main.py                 # FastAPI application entry point
│   ├── routers/                # API endpoint handlers
│   │   ├── profile.py          # User profile & onboarding
│   │   ├── planner.py          # Goal chunking & task management
│   │   └── notification.py     # News & motivational nudges
│   ├── services/               # Business logic & AI integration
│   │   ├── resume_service.py   # Resume parsing (Gemini)
│   │   ├── chunking_service.py # Goal decomposition
│   │   ├── email_service.py    # Motivational emails
│   │   └── news_service.py     # News bulletin service
│   ├── models/                 # Pydantic schemas
│   │   ├── user_schema.py      # User & profile models
│   │   └── goal_schema.py      # Task & goal models
│   └── core/
│       └── config.py           # Environment & settings
├── tests/
│   └── test_api.py             # Comprehensive test suite
├── requirements.txt            # Python dependencies
├── .env.example                # Environment template
└── README.md                   # This file
```

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Virtual environment (venv)
- Gemini API key (optional but recommended)

### Installation

1. **Clone the project**
   ```bash
   cd project_pilot
   ```

2. **Create virtual environment**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate  # On Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env and add your API keys (optional)
   ```

### Running the Server

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Server will be available at: `http://localhost:8000`

- **API Documentation**: `http://localhost:8000/docs` (Swagger UI)
- **Alternative Docs**: `http://localhost:8000/redoc` (ReDoc)

## 📚 API Endpoints

### Profile Management
- `POST /profile/onboard/resume` - Onboard with resume
- `POST /profile/onboard/day-role` - Onboard with questionnaire
- `GET /profile/get/{user_id}` - Retrieve user profile
- `PUT /profile/update/{user_id}` - Update profile
- `DELETE /profile/delete/{user_id}` - Delete profile

### Goal Planning
- `POST /planner/chunk` - Break goal into micro-tasks
- `GET /planner/goals/{user_id}` - Get all user goals
- `POST /planner/task/update` - Update task status
- `GET /planner/task/{task_id}` - Get task details

### Notifications
- `GET /notifications/news/{user_id}` - Get personalized news
- `POST /notifications/nudge` - Generate motivational nudge
- `POST /notifications/nudge/email` - Send nudge via email

### Utility
- `GET /` - API info
- `GET /health` - Health check
- `GET /status` - Service status

## 💡 Usage Examples

### 1. Onboard a User

**Option A: Resume Upload**
```bash
curl -X POST "http://localhost:8000/profile/onboard/resume" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user_123",
    "name": "John Doe",
    "email": "john@example.com",
    "resume_text": "John Doe\nSenior Backend Engineer\nSkills: Python, FastAPI, System Design\n..."
  }'
```

**Option B: Day Role Questionnaire**
```bash
curl -X POST "http://localhost:8000/profile/onboard/day-role" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user_456",
    "name": "Jane Smith",
    "email": "jane@example.com",
    "job_title": "Data Scientist",
    "seniority_level": "Senior",
    "main_skills": ["Python", "SQL", "Machine Learning"],
    "career_goals": ["AI Research", "Team Leadership"],
    "hours_available": 45
  }'
```

### 2. Break Down a Goal

```bash
curl -X POST "http://localhost:8000/planner/chunk" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user_123",
    "goal": "Build a REST API with authentication",
    "available_time_minutes": 120,
    "goal_deadline": "2026-02-15"
  }'
```

**Response:**
```json
{
  "success": true,
  "goal": "Build a REST API with authentication",
  "available_time": 120,
  "total_estimated_time": 115,
  "tasks": [
    {
      "task_id": "task_001",
      "title": "Set up project structure",
      "description": "Initialize FastAPI and configure environment",
      "duration_minutes": 20,
      "priority": "high",
      "steps": ["Create project folder", "Setup venv", "Install dependencies"],
      "difficulty_level": "easy"
    },
    // ... more tasks
  ],
  "personalized_tip": "As a Senior Engineer, focus on architecture first..."
}
```

### 3. Get Personalized News

```bash
curl -X GET "http://localhost:8000/notifications/news/user_123"
```

### 4. Send Motivational Nudge

```bash
curl -X POST "http://localhost:8000/notifications/nudge" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user_123",
    "task_title": "Complete system design document",
    "career_goal": "Become a Principal Engineer"
  }'
```

## 🧪 Testing

Run the complete test suite:

```bash
pytest tests/test_api.py -v
```

Test coverage includes:
- Profile management endpoints
- Goal chunking functionality
- News bulletin delivery
- Motivational nudge generation
- Data validation
- Error handling

## 🔌 Environment Variables

Copy `.env.example` to `.env` and configure:

```env
# Gemini API (recommended for best results)
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=gemini-1.5-pro

# Email (optional for sending nudges)
SENDER_EMAIL=your_email@gmail.com
SENDER_PASSWORD=your_app_password

# News API (optional for real news)
NEWS_API_KEY=your_key_here

# Server
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=False
```

## 🤖 AI Integration

### Gemini API
- **Resume Parsing**: Extracts seniority, skills, and career interests
- **Goal Chunking**: Generates smart task decomposition
- **Nudge Generation**: Creates personalized motivational messages

### Fallback Behavior
If Gemini API is not configured, the app uses:
- **Rule-based resume parsing** (heuristic skill extraction)
- **Template-based chunking** (generic task templates)
- **Mock data** for news and suggestions

This ensures the app works **without API keys** for demonstration.

## 📊 Data Models

### UserProfile
```python
{
  "user_id": "string",
  "name": "string",
  "email": "string",
  "role": {
    "seniority_level": "Junior | Mid | Senior | Executive",
    "top_skills": ["string"],
    "career_interests": ["string"],
    "job_title": "string",
    "industry": "string"
  },
  "energy_level": "low | medium | high",
  "timezone": "string"
}
```

### MicroTask
```python
{
  "task_id": "string",
  "title": "string",
  "description": "string",
  "duration_minutes": "integer",
  "priority": "low | medium | high | urgent",
  "status": "pending | in_progress | completed | skipped",
  "steps": ["string"],
  "difficulty_level": "easy | medium | hard"
}
```

## 🎨 Key Design Principles

1. **Modularity**: Separate routers, services, and models
2. **Async-First**: All I/O operations use async/await
3. **Graceful Degradation**: Works without external APIs
4. **Type Safety**: Pydantic validation for all requests/responses
5. **User-Centric**: Personalization based on professional context
6. **Error Handling**: Comprehensive exception handling with meaningful messages

## 📈 Future Enhancements

- Database integration (SQLite → PostgreSQL)
- User authentication (JWT tokens)
- Task progress tracking and analytics
- Calendar integration
- Slack/Discord notifications
- Mobile app companion
- Advanced ML for task estimation
- Collaborative features

## 📝 License

This project is part of the Python for Reliable AI course capstone.

## 👤 Author

Built as a capstone project for advanced Python and AI integration practices.

---

**Happy Planning! 🚀**

For questions or issues, refer to the API documentation at `/docs` when the server is running.
