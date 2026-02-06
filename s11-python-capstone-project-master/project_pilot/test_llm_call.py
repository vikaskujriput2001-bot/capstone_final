import requests

BASE_URL = 'http://localhost:8000'

# Onboard user
response = requests.post(
    f'{BASE_URL}/profile/onboard/day-role',
    json={
        'user_id': 'test_llm_check',
        'name': 'Test User',
        'email': 'test@example.com',
        'job_title': 'Engineer',
        'seniority_level': 'Mid',
        'main_skills': ['Python'],
        'career_goals': ['Learning'],
        'hours_available': 30
    }
)
print('User onboarded:', response.json()['success'])

# Submit goal to trigger LLM
response = requests.post(
    f'{BASE_URL}/planner/chunk',
    json={
        'user_id': 'test_llm_check',
        'goal': 'Learn Python basics',
        'available_time_minutes': 120,
        'goal_deadline': '2026-02-15'
    }
)

data = response.json()
print('\n' + '='*60)
print('LLM CALL CHECK:')
print('='*60)
print(f'Success: {data.get("success")}')
print(f'Has llm_raw output: {"llm_raw" in data and data["llm_raw"] is not None}')
if data.get('llm_raw'):
    print(f'LLM Output length: {len(data["llm_raw"])} characters')
    print(f'\nFirst 500 chars of output:')
    print('-'*60)
    print(data['llm_raw'][:500])
    print('-'*60)
else:
    print('No llm_raw output!')
    print('\nFull response:')
    import json
    print(json.dumps(data, indent=2))
