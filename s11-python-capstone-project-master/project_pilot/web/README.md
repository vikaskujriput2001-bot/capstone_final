# Project Pilot Web Interface

This directory contains the complete HTML/CSS/JavaScript frontend for Project Pilot.

## Files

- **index.html** - Main welcome page and all forms
- **styles.css** - Complete styling with dark theme and responsive design
- **app.js** - Frontend logic and API integration
- **server.py** - Simple HTTP server to serve the web interface

## Running the Web Interface

### Option 1: Using Python Server (Recommended)

```bash
# From the web directory
python server.py

# Or from project_pilot directory
python web/server.py
```

The server will run on `http://localhost:3000`

### Option 2: Using Live Server in VS Code

1. Install "Live Server" extension in VS Code
2. Right-click on `index.html`
3. Select "Open with Live Server"

### Option 3: Using npx http-server

```bash
npx http-server .
```

## Prerequisites

Make sure the FastAPI backend is running:

```bash
# From project_pilot directory
uvicorn app.main:app --reload
```

The backend should be running on `http://localhost:8000`

## Features

### Welcome Page
- Beautiful gradient background
- Two entry points:
  - Upload Resume
  - Fill Quick Form

### Resume Upload
- Upload professional resume content
- AI parses skills, experience level, interests
- Asks for available hours per week

### Quick Form
- Personal details (name, email)
- Current job title
- Seniority level (Junior, Mid, Senior, Executive)
- Main skills and career goals
- Available hours per week
- Timezone information

### Goal Planning
- Shows user profile summary
- Input: Goal description, available time, deadline
- Generates personalized task breakdown

### Results/Itinerary
- Displays all generated tasks
- Shows task details:
  - Duration in minutes
  - Priority level (High, Medium, Low)
  - Difficulty level
  - Step-by-step breakdown
- Personalized AI tip based on user seniority
- Download plan as text file
- Create another goal or start over

## API Integration

The frontend communicates with these endpoints:

- `POST /profile/onboard/resume` - Process resume
- `POST /profile/onboard/day-role` - Create profile from form
- `POST /planner/chunk` - Generate task plan

## Styling

Modern, responsive design with:
- Purple gradient background
- Clean white cards
- Interactive hover effects
- Mobile-friendly layout
- Dark mode friendly colors
- Loading indicators and error modals

## Browser Support

- Chrome/Edge 90+
- Firefox 88+
- Safari 14+
- Mobile browsers

## Troubleshooting

### "Cannot reach API" error
- Make sure FastAPI is running on port 8000
- Check that CORS is enabled in FastAPI
- Check browser console for specific errors

### CORS errors
- The server.py includes CORS headers
- FastAPI app already has CORS middleware

### Form not submitting
- Check browser console for JavaScript errors
- Verify all required fields are filled
- Check network tab to see API responses

## Development

To modify the interface:
1. Edit `index.html` for structure
2. Edit `styles.css` for styling
3. Edit `app.js` for functionality
4. Changes are live-reloaded if using Live Server
