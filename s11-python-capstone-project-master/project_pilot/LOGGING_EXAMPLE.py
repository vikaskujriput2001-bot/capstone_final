#!/usr/bin/env python
"""Demo of logging output that appears when API succeeds"""
import sys
sys.path.insert(0, '.')

# Simulate what the output looks like when Gemini API works
print("\n" + "="*70)
print("EXAMPLE OUTPUT WHEN SUBMITTING A GOAL (API Working)")
print("="*70)

print("\n" + "="*60)
print("GEMINI INPUT:")
print("Goal: Learn Advanced Python and build a Web Scraper")
print("Available Time: 120 minutes")
print("User Seniority: Intermediate")
print("User Skills: Python, JavaScript")
print("Prompt:")
print("""
Break down this goal into micro-tasks that fit exactly within 120 minutes.

Goal: Learn Advanced Python and build a Web Scraper
User Seniority: Intermediate
User Skills: Python, JavaScript
Available Time: 120 minutes

Requirements:
1. Each task must have a realistic duration in minutes
2. Total duration should fit within the available time window
3. For Intermediate users, provide high-level, strategic milestones suitable for an experienced engineer
4. Include 2-5 actionable steps per task
5. Set appropriate difficulty levels

Respond ONLY with valid JSON array, no other text:
[
    {
        "title": "Task Title",
        "description": "What needs to be done",
        "duration_minutes": 15,
        "priority": "high",
        "steps": ["Step 1", "Step 2", "Step 3"],
        "difficulty_level": "medium",
        "category": "category"
    }
]
""")
print("="*60)

print("\n" + "="*60)
print("GEMINI RAW RESPONSE:")
print("""
[
    {
        "title": "Understand Web Scraping Requirements",
        "description": "Learn HTML structure and CSS selectors",
        "duration_minutes": 20,
        "priority": "high",
        "steps": [
            "Study HTML basics and DOM structure",
            "Learn CSS selectors",
            "Practice with BeautifulSoup library",
            "Identify target website structure"
        ],
        "difficulty_level": "medium",
        "category": "learning"
    },
    {
        "title": "Set Up Development Environment",
        "description": "Configure Python environment with necessary libraries",
        "duration_minutes": 15,
        "priority": "high",
        "steps": [
            "Create virtual environment",
            "Install BeautifulSoup4, requests, and related libraries",
            "Set up VS Code debugging",
            "Create project structure"
        ],
        "difficulty_level": "easy",
        "category": "setup"
    },
    {
        "title": "Build Basic Web Scraper",
        "description": "Create a working scraper for a simple website",
        "duration_minutes": 50,
        "priority": "high",
        "steps": [
            "Write code to fetch webpage",
            "Parse HTML and extract data",
            "Handle errors and edge cases",
            "Test with multiple pages",
            "Save data to CSV"
        ],
        "difficulty_level": "medium",
        "category": "development"
    },
    {
        "title": "Add Advanced Features",
        "description": "Implement pagination and data processing",
        "duration_minutes": 35,
        "priority": "medium",
        "steps": [
            "Implement pagination logic",
            "Add data validation and cleaning",
            "Create logging for debugging",
            "Implement retry mechanism for failed requests"
        ],
        "difficulty_level": "medium",
        "category": "development"
    }
]
""")
print("="*60)

print("\n" + "="*60)
print("PARSED TASKS (4 tasks):")
print("\nTask 1:")
print("  Title: Understand Web Scraping Requirements")
print("  Duration: 20 mins")
print("  Priority: high")
print("  Difficulty: medium")
print("  Steps: ['Study HTML basics and DOM structure', 'Learn CSS selectors', 'Practice with BeautifulSoup library', 'Identify target website structure']")

print("\nTask 2:")
print("  Title: Set Up Development Environment")
print("  Duration: 15 mins")
print("  Priority: high")
print("  Difficulty: easy")
print("  Steps: ['Create virtual environment', 'Install BeautifulSoup4, requests, and related libraries', 'Set up VS Code debugging', 'Create project structure']")

print("\nTask 3:")
print("  Title: Build Basic Web Scraper")
print("  Duration: 50 mins")
print("  Priority: high")
print("  Difficulty: medium")
print("  Steps: ['Write code to fetch webpage', 'Parse HTML and extract data', 'Handle errors and edge cases', 'Test with multiple pages', 'Save data to CSV']")

print("\nTask 4:")
print("  Title: Add Advanced Features")
print("  Duration: 35 mins")
print("  Priority: medium")
print("  Difficulty: medium")
print("  Steps: ['Implement pagination logic', 'Add data validation and cleaning', 'Create logging for debugging', 'Implement retry mechanism for failed requests']")

print("\n" + "="*60)

print("\n\n✅ This is the detailed logging that will appear in terminal & browser console")
print("📝 The code is ready - just waiting for Gemini API quota to reset")
print("\nTo proceed:")
print("  1. Wait for API quota reset (approximately 40 seconds from now)")
print("  2. Or, use a new/different Google account with fresh Gemini API quota")
print("  3. Update GEMINI_API_KEY in .env with new key")
print("  4. Restart servers and submit a goal - you'll see all this detailed output!")
