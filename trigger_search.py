import requests
import time

user_id = 'god_dev'
search_url = 'http://localhost:5000/api/v1/jobs/search'
status_url = 'http://localhost:5000/api/v1/jobs/status/'
apps_url = f'http://localhost:5000/api/v1/applications/{user_id}'

print(f"🚀 Triggering search for {user_id}...")
r = requests.post(search_url, json={'user_id': user_id, 'num_jobs': 5})
data = r.json()
job_id = data.get('job_id')
print(f"✅ Job Queued: {job_id}")

for _ in range(10):
    time.sleep(2)
    r = requests.get(status_url + job_id)
    status = r.json()
    print(f"🕒 Status: {status.get('status')} - Applications: {status.get('applications_count')}")
    if status.get('status') == 'completed' or status.get('status') == 'failed':
        break

r = requests.get(apps_url)
print(f"\n📁 Total Applications in DB: {r.json().get('total')}")
