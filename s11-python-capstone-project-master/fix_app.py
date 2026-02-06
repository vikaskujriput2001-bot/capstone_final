#!/usr/bin/env python3
import re

# Read the file
with open(r'c:\Users\lenovo\OneDrive\Documents\Agentic_AI\capstone-1\s11-python-capstone-project-master\project_pilot\web\app.js', 'r') as f:
    content = f.read()

# Find and replace the currentGoal assignment
old_pattern = r'''currentGoal = \{
                goal: data\.goal,
                availableTime: data\.available_time,
                totalEstimatedTime: data\.total_estimated_time,
                personalizedTip: data\.personalized_tip,
                llm_raw: data\.llm_raw \|\| null
            \};'''

new_text = '''currentGoal = {
                goal: data.goal,
                availableTime: data.available_time,
                totalEstimatedTime: data.total_estimated_time,
                personalizedTip: data.personalized_tip,
                tasks: data.tasks,
                llm_raw: data.llm_raw || null
            };'''

content = re.sub(old_pattern, new_text, content, flags=re.MULTILINE)

# Write back
with open(r'c:\Users\lenovo\OneDrive\Documents\Agentic_AI\capstone-1\s11-python-capstone-project-master\project_pilot\web\app.js', 'w') as f:
    f.write(content)

print("Fixed app.js - added tasks to currentGoal")
