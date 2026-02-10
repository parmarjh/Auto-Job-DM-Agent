# 🤖 Auto Job DM Agent - Complete Project Index

**Version:** 1.0.0  
**Status:** Production Ready  
**Date:** February 2024

---

## 📋 Project Overview

A fully-functional automation system that:
- 🔍 Scrapes jobs from LinkedIn, Naukri, Indeed
- 🎯 Smart matches jobs to your profile
- ⚡ Auto-applies and sends personalized DMs
- 📊 Tracks recruiter responses
- 💬 Integrates with Slack (two-way)

**Tech Stack:** Python, Flask, Slack Bolt, SQLite, Docker

---

## 📁 File Structure & Descriptions

### Core Application Files

#### `job_agent_system.py` (25 KB)
**The brain of the system** - Contains all job matching and automation logic

**Key Classes:**
- `JobPosting` - Data model for jobs
- `UserProfile` - User preferences and settings
- `JobDatabase` - SQLite database manager
- `JobScraper` - Scrapes Indeed, Naukri, LinkedIn
- `JobMatcher` - Calculates job match scores (0-100)
- `DMGenerator` - Creates personalized recruiter messages
- `JobAgent` - Orchestrates the entire workflow

**What it does:**
1. Scrapes job postings from multiple platforms
2. Matches jobs to user profile criteria
3. Generates personalized direct messages
4. Saves applications to database
5. Tracks recruiter responses

**Usage:**
```python
from job_agent_system import JobAgent, JobDatabase, UserProfile

db = JobDatabase()
agent = JobAgent(db)

# In async context:
matched_jobs, applications = await agent.process_user_jobs(user_id, num_jobs=20)
```

---

#### `slack_bot.py` (18 KB)
**User interface** - All Slack interactions happen here

**Key Commands:**
- `/setup-job-search` - Interactive form for user preferences
- `/start-job-search` - Trigger job matching
- `/my-applications` - View all applications
- `/job-stats` - Display statistics
- `/pause-search` / `/resume-search` - Control automation
- `/help` - Show available commands

**What it does:**
1. Handles all Slack slash commands
2. Opens interactive modals for user input
3. Sends formatted messages to users
4. Calls Job Agent core system
5. Logs user activities

**Usage:**
```bash
python slack_bot.py
# Listens on port 3000
# Requires: SLACK_BOT_TOKEN, SLACK_SIGNING_SECRET
```

---

#### `api_server.py` (13 KB)
**REST API** - External integrations and programmatic access

**Endpoints:**
- `POST /api/v1/user` - Create user profile
- `GET /api/v1/user/:id` - Retrieve profile
- `PUT /api/v1/user/:id` - Update preferences
- `POST /api/v1/jobs/search` - Trigger job search
- `GET /api/v1/jobs/status/:id` - Check job search status
- `GET /api/v1/applications/:id` - View applications
- `GET /api/v1/stats/:id` - Get statistics
- `POST /api/v1/webhook/recruiter-response` - Log recruiter reply
- `POST /api/v1/webhook/interview-scheduled` - Log interview

**What it does:**
1. Provides REST interface for all functionality
2. Manages background job processing
3. Handles webhooks from external systems
4. Returns JSON responses
5. Enables mobile/web dashboard integration

**Usage:**
```bash
python api_server.py
# Listens on port 5000
# Base URL: http://localhost:5000/api/v1
```

---

### Configuration Files

#### `.env.example` (1.4 KB)
**Template for environment variables**

Copy to `.env` and fill with your actual credentials:
```bash
cp .env.example .env
nano .env
```

**Required:**
- `SLACK_BOT_TOKEN` - Get from https://api.slack.com/apps
- `SLACK_SIGNING_SECRET` - Get from https://api.slack.com/apps

**Optional:**
- Database configuration
- Job platform API keys
- Server ports
- Automation settings

---

#### `requirements.txt` (566 B)
**Python package dependencies**

Key packages:
- `slack-bolt` - Slack bot framework
- `flask` - REST API framework
- `aiohttp` - Async HTTP requests
- `beautifulsoup4` - Web scraping
- `python-dotenv` - Environment variables
- `sqlite3` - Database (built-in)

**Install:**
```bash
pip install -r requirements.txt
```

---

#### `Dockerfile` (466 B)
**Docker image configuration**

- Base: Python 3.11 slim
- Exposes ports 5000 (API) and 3000 (Slack bot)
- Health checks enabled
- Runs both services simultaneously

**Build and run:**
```bash
docker build -t job-agent .
docker run -p 5000:5000 -p 3000:3000 --env-file .env job-agent
```

---

#### `docker-compose.yml` (2 KB)
**Multi-container orchestration for local development**

Services defined:
- `api-server` - Flask API on port 5000
- `slack-bot` - Slack bot on port 3000
- `postgres` (optional) - PostgreSQL database
- `redis` (optional) - Cache/job queue
- `nginx` (optional) - Reverse proxy

**Run all services:**
```bash
docker-compose up -d
docker-compose logs -f
```

---

### Documentation Files

#### `README.md` (9.6 KB)
**Quick reference guide** - Start here!

Contains:
- Feature overview
- File structure
- Quick start (3 steps)
- API endpoint table
- Database schema
- Troubleshooting guide
- Performance tips
- Cost estimation
- Next steps

**Read this for:** Quick overview and getting started

---

#### `SETUP_GUIDE.md` (10.7 KB)
**Comprehensive setup instructions**

Contains:
- Prerequisites and requirements
- Step-by-step local setup
- Slack app configuration
- Docker deployment
- Cloud deployment (Heroku, AWS, GCP)
- Full API documentation with examples
- Database schema details
- Production checklist
- Advanced features

**Read this for:** Complete setup and production deployment

---

#### `ARCHITECTURE.md` (18.3 KB)
**System design and technical documentation**

Contains:
- High-level architecture diagram
- Data flow diagrams (3 main flows)
- Component descriptions
- Deployment architectures
- Scaling considerations
- Security considerations
- Monitoring setup
- Integration points

**Read this for:** Understanding how everything works together

---

#### `setup.sh` (2.1 KB)
**Automated setup script** - One command setup!

**What it does:**
1. ✓ Checks Python 3 installation
2. ✓ Creates virtual environment
3. ✓ Installs dependencies
4. ✓ Initializes database
5. ✓ Copies .env template
6. ✓ Shows next steps

**Usage:**
```bash
bash setup.sh
```

---

### Database Files (Created at Runtime)

#### `job_agent.db` (SQLite)
Created automatically on first run. Contains:
- `user_profiles` - User preferences
- `jobs` - Job postings
- `applications` - Application tracking
- `slack_activity` - Audit trail

---

## 🚀 Getting Started (3 Steps)

### Step 1: Setup
```bash
bash setup.sh
```
Creates virtual environment and installs dependencies.

### Step 2: Configure
```bash
# Get credentials from https://api.slack.com/apps
nano .env

# Enter your:
# SLACK_BOT_TOKEN=xoxb-...
# SLACK_SIGNING_SECRET=...
```

### Step 3: Run
```bash
# Option A: Docker
docker-compose up -d

# Option B: Manual
python slack_bot.py &
python api_server.py &
```

Then in Slack: `/help`

---

## 📚 Reading Guide

**New to the project?**
1. Start: `README.md` - Overview
2. Setup: `SETUP_GUIDE.md` - Installation
3. Learn: `ARCHITECTURE.md` - How it works
4. Code: Read `job_agent_system.py` - Core logic

**Deploying to production?**
1. Review: `SETUP_GUIDE.md` → "Cloud Deployment" section
2. Study: `ARCHITECTURE.md` → "Deployment Architecture"
3. Configure: Update `.env` with production secrets
4. Deploy: Follow your cloud provider's guide

**Contributing to the project?**
1. Understand: `ARCHITECTURE.md` - System design
2. Review: Code comments in `.py` files
3. Setup: Local development with `docker-compose`
4. Test: Run with `pytest` (see requirements.txt)

---

## 🔌 API Quick Reference

### Create User
```bash
curl -X POST http://localhost:5000/api/v1/user \
  -H "Content-Type: application/json" \
  -d '{
    "slack_user_id": "U123456",
    "job_titles": ["Software Engineer"],
    "keywords": ["Python", "React"],
    "locations": ["San Francisco"],
    "experience": "2-5"
  }'
```

### Start Job Search
```bash
curl -X POST http://localhost:5000/api/v1/jobs/search \
  -H "Content-Type: application/json" \
  -d '{"user_id": "user_U123456", "num_jobs": 20}'
```

### Get Applications
```bash
curl http://localhost:5000/api/v1/applications/user_U123456
```

---

## 💬 Slack Commands

| Command | Purpose | Example |
|---------|---------|---------|
| `/help` | Show all commands | `/help` |
| `/setup-job-search` | Configure preferences | `/setup-job-search` |
| `/start-job-search` | Find and apply to jobs | `/start-job-search` |
| `/my-applications` | View all applications | `/my-applications` |
| `/job-stats` | Show statistics | `/job-stats` |
| `/pause-search` | Stop automation | `/pause-search` |
| `/resume-search` | Resume automation | `/resume-search` |

---

## 🏗️ Architecture at a Glance

```
Slack User
    ↓
[Slack Bot]  ←→  [Job Agent Core]  ←→  [Database]
    ↓                                          ↓
REST API (Flask)  ←→  Job Scraper          SQLite
    ↓
External Integrations (CRM, Email, etc.)
```

---

## 📊 Data Flow Example

```
User: /start-job-search
    ↓
Slack Bot receives command
    ↓
Bot calls JobAgent.process_user_jobs()
    ↓
JobAgent:
    1. Gets user profile from DB
    2. Scrapes Indeed, Naukri, LinkedIn
    3. Matches jobs to profile (score > 50%)
    4. Generates personalized DMs
    5. Saves applications to DB
    ↓
Bot sends results to Slack:
"Found 15 matching jobs, applied to 12"
```

---

## ⚙️ Configuration Matrix

| Component | File | Port | Key Setting |
|-----------|------|------|-------------|
| Slack Bot | `slack_bot.py` | 3000 | `SLACK_BOT_TOKEN` |
| API Server | `api_server.py` | 5000 | `SLACK_SIGNING_SECRET` |
| Database | `job_agent.db` | N/A | `DATABASE_PATH` |
| Docker | `docker-compose.yml` | 5000, 3000 | `.env` file |

---

## 🔒 Security Checklist

- [ ] `.env` not committed to git (add to `.gitignore`)
- [ ] Use environment variables for all secrets
- [ ] Enable HTTPS in production
- [ ] Rate limit API endpoints
- [ ] Validate all user input
- [ ] Use strong Slack signing secret
- [ ] Regular database backups
- [ ] Monitor error logs
- [ ] Audit user actions

---

## 📈 Performance Tips

1. **Cache Results** - Store job matches for 24 hours
2. **Batch Operations** - Process multiple jobs at once
3. **Async Operations** - Use asyncio for scraping
4. **Database Indexing** - Index frequently queried columns
5. **Connection Pooling** - Reuse HTTP connections
6. **Rate Limiting** - Implement exponential backoff
7. **Cleanup** - Remove old jobs after 30 days

---

## 🐛 Troubleshooting

| Issue | Cause | Solution |
|-------|-------|----------|
| Bot not responding | Wrong webhook URL | Check Slack app settings |
| No jobs found | Bad keywords | Try broader search terms |
| API errors | Missing .env | Copy .env.example to .env |
| Database locked | Concurrent access | Restart service |
| Slow responses | Too many jobs | Reduce MAX_APPLICATIONS_PER_RUN |

See **SETUP_GUIDE.md** for more detailed troubleshooting.

---

## 🎓 Key Concepts

### Match Score
- Calculated 0-100 based on job relevance
- Considers: title, keywords, location, skills
- Jobs with score < 50 are filtered out
- Adjustable via `MIN_MATCH_SCORE` setting

### Personalization Levels
- **Low**: Generic template (fastest)
- **Medium**: Balanced personalization
- **High**: Highly customized messages (best results)

### Application Status Flow
```
pending → applied → dm_sent → recruiter_replied → interview_scheduled
```

### Job Platforms
- **Indeed** - Largest job board, web scraping
- **Naukri** - Popular in India, web scraping
- **LinkedIn** - Requires official API approval

---

## 📞 Support & Resources

- **Slack API Docs** - https://api.slack.com/
- **Flask Documentation** - https://flask.palletsprojects.com/
- **SQLite Reference** - https://www.sqlite.org/docs.html
- **Docker Guide** - https://docs.docker.com/
- **GitHub Issues** - Report bugs and request features

---

## 📝 File Dependencies Graph

```
slack_bot.py
    ↓
job_agent_system.py (core)
    ↓
    ├─ job_agent.db (SQLite)
    ├─ requests (Indeed, Naukri scraping)
    └─ aiohttp (async HTTP)

api_server.py
    ↓
    ├─ job_agent_system.py
    └─ Flask
```

---

## ✨ Next Steps

1. ✅ Read `README.md` for overview
2. ✅ Follow `setup.sh` for setup
3. ✅ Configure `.env` with Slack credentials
4. ✅ Test with `docker-compose up`
5. ✅ Try `/setup-job-search` in Slack
6. ✅ Run `/start-job-search` to find jobs
7. ✅ Deploy to production (Heroku/AWS)
8. ✅ Monitor with `/job-stats`
9. ✅ Optimize based on results
10. ✅ Scale with PostgreSQL + Redis

---

## 📄 License

MIT License - See LICENSE file if present

---

## 🎉 You're Ready!

You now have a complete, production-ready job automation system!

**Questions?** See README.md or SETUP_GUIDE.md

**Ready to deploy?** Follow SETUP_GUIDE.md → Cloud Deployment

**Want to understand the code?** Start with ARCHITECTURE.md

---

**Made with ❤️ for job seekers**

*Last Updated: February 2024*
*Version: 1.0.0*
