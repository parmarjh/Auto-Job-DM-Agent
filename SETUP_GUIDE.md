# ⚙️ Setup Guide - LinkedIn Job Agent

Follow these steps to get your automated LinkedIn job search system running.

## 📋 Prerequisites

- **Python 3.9+**
- **pip** (Python package manager)
- **Virtual Environment** (recommended)

---

## 🚀 Local Setup

### 1. Clone & Prepare
```bash
git clone <your-repo-url>
cd job-agent
```

### 2. Environment Configuration
Create a `.env` file from the example:
```bash
cp .env.example .env
```
Key variables to check:
- `PORT`: Set the API server port (default 5000).
- `DATABASE_PATH`: Path to the SQLite database file.

### 3. Install Requirements
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 4. Initialize Database
```bash
python -c "from job_agent_system import JobDatabase; JobDatabase()"
```

### 5. Start the Server
```bash
python api_server.py
```

---

## 📡 Using the API

### Create Your Profile
Send a POST request to `/api/v1/user` with your job preferences:
```json
{
  "user_id": "my_unique_id",
  "job_titles": ["Software Engineer", "Backend Developer"],
  "keywords": ["Python", "Flask", "PostgreSQL"],
  "locations": ["Remote", "New York"],
  "experience": "2-5",
  "skills": ["Python", "REST API", "Docker"]
}
```

### Start searching
Trigger the search process:
```bash
curl -X POST http://localhost:5000/api/v1/jobs/search -H "Content-Type: application/json" -d '{"user_id": "my_unique_id"}'
```

---

## 🛠️ Customization

- **Scraping Logic**: Modify `JobScraper` in `job_agent_system.py`.
- **Match Scoring**: Adjust weights in `JobMatcher.calculate_match_score`.
- **DM Templates**: Update templates in `DMGenerator.TEMPLATES`.

---

## ⚠️ Troubleshooting

- **No Jobs Found**: LinkedIn's public search pages may change their HTML structure. Update the CSS selectors in `job_agent_system.py` if needed.
- **Database Locked**: Ensure no other process is holding a connection to `job_agent.db`.
