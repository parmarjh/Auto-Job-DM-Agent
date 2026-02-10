# 🤖 LinkedIn Job Agent

An intelligent automation system that finds LinkedIn jobs, matches them to your profile, and automates recruiter outreach.

## 🚀 Overview

The LinkedIn Job Agent is designed to streamline your job search by:
1. **Finding** jobs on LinkedIn based on your preferences.
2. **Matching** jobs to your profile using a smart scoring algorithm.
3. **Applying** and sending personalized DMs to recruiters.
4. **Tracking** applications and recruiter responses via a REST API.

---

## 📂 File Structure

```
job-agent/
├── job_agent_system.py       # Core agent logic & LinkedIn scraper
├── api_server.py             # Flask REST API
├── requirements.txt          # Python dependencies
├── .env.example             # Configuration template
├── README.md               # This file
└── SETUP_GUIDE.md           # Setup instructions
```

---

## 🛠️ Quick Start

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Environment**:
   Copy `.env.example` to `.env` and configure your settings.

3. **Initialize Database**:
   ```bash
   python -c "from job_agent_system import JobDatabase; JobDatabase()"
   ```

4. **Run the API Server**:
   ```bash
   python api_server.py
   ```

---

## 📡 API Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/api/v1/user` | Create/Update user profile |
| GET | `/api/v1/user/:id` | Get user profile |
| POST | `/api/v1/jobs/search` | Trigger LinkedIn job search |
| GET | `/api/v1/jobs/status/:id` | Check search status |
| GET | `/api/v1/applications/:id` | View all applications |
| GET | `/api/v1/stats/:id` | Get success statistics |

---

## ⚙️ Features

- **LinkedIn Only**: Focused scraping logic for LinkedIn job postings.
- **Smart Matching**: Scores jobs based on keywords, skills, experience, and salary.
- **Auto-DM**: Generates personalized outreach messages for recruiters.
- **Scalable**: Built with a clean API-first architecture.

---

## ⚠️ Disclaimer

- This tool is for educational purposes. Web scraping may violate LinkedIn's Terms of Service.
- For production environments, use the official LinkedIn API.
- Always review automated messages before sending to maintain professional quality.
