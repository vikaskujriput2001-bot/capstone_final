# Project Pilot - Complete Setup & Testing Guide

## ✅ Both Servers Running

You now have:
1. **FastAPI Backend** running on `http://localhost:8000`
2. **Web Frontend** running on `http://localhost:3000`

## 🚀 How to Test

### Option 1: Using the Web Interface (Recommended)

1. **Open your browser** and go to: `http://localhost:3000`
2. You should see the beautiful Project Pilot welcome page

### Option 2: Test in Browser Console

If you want to test API calls directly:

```javascript
// Test 1: Check if API is healthy
fetch('http://localhost:8000/health')
  .then(r => r.json())
  .then(d => console.log('Health:', d))

// Test 2: Onboard with form
const profileData = {
  "user_id": "test_user_123",
  "name": "John Doe",
  "email": "john@example.com",
  "job_title": "Senior Backend Engineer",
  "seniority_level": "Senior",
  "main_skills": ["Python", "FastAPI", "Database Design"],
  "career_goals": ["System Design", "Team Leadership"],
  "hours_available": 40
};

fetch('http://localhost:8000/profile/onboard/day-role', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify(profileData)
})
.then(r => r.json())
.then(d => console.log('Profile:', d))
```

## 📋 Complete User Journey

### Step 1: Welcome Page
- Click either "Start with Resume" or "Start with Form"

### Step 2: Enter Your Details

**Option A - Resume Upload:**
- Name: John Doe
- Email: john@example.com
- Resume: Paste your resume content (or example below)
- Hours Available: 40

**Option B - Quick Form:**
- Name: John Doe
- Email: john@example.com
- Job Title: Senior Backend Engineer
- Seniority: Senior (or choose your level)
- Skills: Python, FastAPI, System Design
- Career Goals: AI, Microservices, Leadership
- Hours Available: 40

### Step 3: Plan Your Goal
- Goal: "Build a REST API with user authentication"
- Available Time: 120 minutes
- Deadline: (optional)

### Step 4: See Results
- View your personalized task plan
- Download as text file
- Plan another goal

## 🛠️ Troubleshooting

### Issue: "Cannot reach API" or "API Error"

**Solution:**
1. Open browser DevTools (F12)
2. Go to Console tab
3. Look for error messages
4. Check if both servers are running:

```powershell
# Check port 8000 (FastAPI)
netstat -ano | findstr :8000

# Check port 3000 (Web)
netstat -ano | findstr :3000
```

### Issue: Form doesn't submit

**Solution:**
1. Open DevTools Console (F12)
2. You should see log messages like:
   - "Submitting form for: {...}"
   - "Response status: 200"
   - "API Response: {...}"
3. If you see errors, check:
   - All required fields are filled
   - No JavaScript syntax errors
   - FastAPI is running and responding

### Issue: "Module not found" errors

**Solution - Install missing packages:**
```bash
pip install -r requirements.txt
```

## 📊 Sample Resume Text (for testing)

```
JOHN DOE
Senior Backend Engineer | San Francisco, CA

PROFESSIONAL SUMMARY
Experienced backend engineer with 7 years of expertise in building scalable 
distributed systems and microservices architecture. Proficient in Python, 
FastAPI, and modern DevOps practices.

EXPERIENCE
Senior Backend Engineer - TechCorp Inc (2021-Present)
- Designed and implemented microservices architecture using FastAPI
- Led team of 5 engineers on critical infrastructure projects
- Reduced API response time by 40% through optimization

Backend Engineer - StartupXYZ (2018-2021)
- Developed REST APIs with FastAPI and Flask
- Implemented database optimization strategies

Junior Developer - Early Days (2016-2018)
- Built web applications with Python and Django

SKILLS
Languages: Python, JavaScript, SQL
Frameworks: FastAPI, Flask, Django
Databases: PostgreSQL, MongoDB, Redis
DevOps: Docker, Kubernetes, AWS
System Design: Microservices, Event-driven Architecture

EDUCATION
BS Computer Science - University of California (2016)

CERTIFICATIONS
AWS Solutions Architect Associate
```

## 🔍 API Endpoints Reference

### Profile Endpoints
- `POST /profile/onboard/resume` - Upload resume
- `POST /profile/onboard/day-role` - Fill questionnaire
- `GET /profile/get/{user_id}` - Get user profile
- `PUT /profile/update/{user_id}` - Update profile
- `DELETE /profile/delete/{user_id}` - Delete profile

### Planner Endpoints
- `POST /planner/chunk` - Generate task plan
- `GET /planner/goals/{user_id}` - Get all goals
- `GET /planner/task/{task_id}` - Get task details

### Utility Endpoints
- `GET /` - API info
- `GET /health` - Health check
- `GET /status` - Service status

## 📝 Example API Request (curl)

```bash
# Create profile from form
curl -X POST "http://localhost:8000/profile/onboard/day-role" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user_123",
    "name": "John Doe",
    "email": "john@example.com",
    "job_title": "Senior Engineer",
    "seniority_level": "Senior",
    "main_skills": ["Python", "FastAPI"],
    "career_goals": ["System Design"],
    "hours_available": 40
  }'
```

## ✨ Features Overview

### 1. Smart Profile Detection
- Upload resume → AI extracts skills, experience, interests
- Quick form → Manual input for immediate planning

### 2. AI-Powered Goal Chunking
- Break goals into micro-tasks
- Adapt complexity based on your seniority level
- Time-box each task automatically

### 3. Personalized Recommendations
- Seniority-aware task allocation
- Personalized tips based on your level
- Career-aligned task prioritization

### 4. Beautiful Modern UI
- Gradient backgrounds
- Responsive design (mobile-friendly)
- Real-time loading indicators
- Error handling with clear messages

## 📚 Next Steps

1. **Test the Web Interface** - http://localhost:3000
2. **Try both onboarding options** (resume vs. form)
3. **Create multiple goal plans** to see different task breakdowns
4. **Check Console (F12)** to see API communication logs
5. **Download your plans** as text files for reference

## 🎯 Feature Highlights

✅ **Multi-page navigation** - Smooth transitions between pages
✅ **Form validation** - All fields required before submission
✅ **Loading indicators** - Visual feedback during API calls
✅ **Error handling** - User-friendly error messages
✅ **Responsive design** - Works on desktop, tablet, mobile
✅ **Downloadable plans** - Export your task lists
✅ **State management** - Remembers your profile across steps
✅ **API integration** - Fully connected to FastAPI backend

## 🐛 Debug Mode

To enable detailed logging:
1. Open DevTools Console (F12)
2. Type: `localStorage.setItem('debug', 'true')`
3. Reload the page

You'll see all API requests and responses logged in the console.

---

**Everything is ready! Visit http://localhost:3000 to start planning your goals.** 🚀
