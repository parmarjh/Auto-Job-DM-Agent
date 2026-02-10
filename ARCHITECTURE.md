# Job Agent System Architecture

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                         SLACK WORKSPACE                              │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐  │
│  │  User Commands   │  │  User Feedback   │  │  Notifications   │  │
│  │  /setup-search   │  │  Interview Date  │  │  Match Found     │  │
│  │  /start-search   │  │  Recruiter Reply │  │  Recruiter Reply │  │
│  └────────┬─────────┘  └────────┬─────────┘  └─────────┬────────┘  │
└───────────┼──────────────────────┼──────────────────────┼────────────┘
            │                      │                      │
            └──────────────────────┴──────────────────────┘
                          Slack WebSocket
                                  │
┌─────────────────────────────────▼─────────────────────────────────────┐
│                       SLACK BOT SERVICE (Port 3000)                    │
│                     (slack_bot.py - Bolt Framework)                   │
│                                                                        │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐  │
│  │  Command Handler │  │  Modal Handler   │  │  Message Parser  │  │
│  │  /setup-search   │  │  Job Preferences │  │  Context Aware   │  │
│  │  /start-search   │  │  Experience Lvl  │  │  Error Handler   │  │
│  │  /my-apps        │  │  Skills & Salary │  └──────────────────┘  │
│  └────────┬─────────┘  └────────┬─────────┘                         │
│           │                     │                                    │
│           └─────────────┬───────┘                                    │
│                         │                                            │
│                  ┌──────▼──────┐                                     │
│                  │ Job Agent   │                                     │
│                  │ & Database  │                                     │
│                  └──────┬──────┘                                     │
└───────────────────────────┼───────────────────────────────────────────┘
                            │
                            │ Local Function Calls
                            │
┌───────────────────────────▼───────────────────────────────────────────┐
│                    JOB AGENT CORE SYSTEM                               │
│                 (job_agent_system.py - AsyncIO)                       │
│                                                                        │
│  ┌─────────────────────┐  ┌─────────────────────┐                   │
│  │  Job Scraper        │  │  Job Matcher        │                   │
│  │  ├─ Indeed          │  │  ├─ Title Scoring   │                   │
│  │  ├─ Naukri          │  │  ├─ Keyword Match   │                   │
│  │  └─ LinkedIn (API)  │  │  ├─ Location Match  │                   │
│  │                     │  │  └─ Skills Match    │                   │
│  └──────────┬──────────┘  └──────────┬──────────┘                   │
│             │                        │                               │
│             └────────────┬───────────┘                               │
│                          │                                           │
│              ┌───────────▼───────────┐                              │
│              │  DM Generator         │                              │
│              │  ├─ Low (Generic)     │                              │
│              │  ├─ Medium (Balanced) │                              │
│              │  └─ High (Personal)   │                              │
│              └───────────┬───────────┘                              │
└───────────────────────────┼──────────────────────────────────────────┘
                            │
                            │ SQL Queries
                            │
┌───────────────────────────▼──────────────────────────────────────────┐
│                    DATABASE LAYER (SQLite)                            │
│                 (job_agent.db - Persistent Storage)                  │
│                                                                       │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐              │
│  │ Users Table  │  │ Jobs Table   │  │ Applications │              │
│  ├─ Profile    │  ├─ Job Details │  ├─ Status      │              │
│  ├─ Prefs      │  ├─ Score       │  ├─ DM Content  │              │
│  └─ Settings   │  └─ Posted Date │  └─ Recruiter   │              │
│                │                │     Response    │              │
│  ┌──────────────────────────────┐  ├─ Interview   │              │
│  │ Slack Activity Log           │  │ Schedule     │              │
│  │ (Audit Trail)                │  └──────────────┘              │
│  └──────────────────────────────┘                                │
└────────────────────────────────────────────────────────────────────┘
                            ▲
                            │ REST API Calls
                            │
┌───────────────────────────┴───────────────────────────────────────────┐
│                 REST API SERVER (Port 5000)                           │
│                   (api_server.py - Flask)                            │
│                                                                       │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐     │
│  │ User Endpoints  │  │ Job Endpoints   │  │ App Endpoints   │     │
│  │ POST /user      │  │ POST /jobs/     │  │ GET /apps/      │     │
│  │ GET /user/:id   │  │ search          │  │ /webhook/reply  │     │
│  │ PUT /user/:id   │  │ GET /jobs/      │  │ /webhook/       │     │
│  │ GET /stats/:id  │  │ status/:id      │  │ interview       │     │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘     │
│                                                                       │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │ Background Job Queue (Threading)                            │   │
│  │ - Job Search Async Tasks                                   │   │
│  │ - Application Processing                                   │   │
│  │ - DM Scheduling                                            │   │
│  └─────────────────────────────────────────────────────────────┘   │
└────────────────────────────────────────────────────────────────────────┘
                            ▲
                            │ HTTP Requests
                            │
                    ┌───────┴────────┐
                    │                │
            ┌───────▼──────┐  ┌──────▼───────┐
            │  Web Browsers │  │  Mobile Apps │
            │  (Dashboard)  │  │  (Optional)  │
            └───────────────┘  └──────────────┘
```

## Data Flow Diagrams

### 1. User Setup Flow
```
User opens Slack
       │
       ▼
   /help command
       │
       ▼
   /setup-job-search
       │
       ├─► Slack Bot opens Modal
       │   └─► User fills form
       │       └─► Submit
       │           └─► Validate input
       │               └─► Create UserProfile
       │                   └─► Save to Database
       │                       └─► Confirm message
       │
       ▼
User receives confirmation in Slack
```

### 2. Job Search & Auto-Apply Flow
```
User runs /start-job-search
       │
       ▼
Slack Bot receives command
       │
       ├─► Queue background job
       │   └─► Send "processing..." message
       │
       ▼
Job Agent Core (Async)
       │
       ├─► Get user profile from DB
       │
       ├─► Scrape jobs from:
       │   ├─ Indeed
       │   ├─ Naukri
       │   └─ LinkedIn (API)
       │
       ├─► Match jobs to profile
       │   └─► Calculate match score
       │       └─► Filter score > 50%
       │
       ├─► For each matched job:
       │   ├─► Save job to DB
       │   ├─► Create application record
       │   ├─► Generate personalized DM
       │   └─► Save DM to DB
       │
       ▼
Job Agent completes
       │
       ▼
Slack Bot notified
       │
       ├─► Send results message
       │   └─► "Found X jobs, applied to Y"
       │
       ▼
User sees update in Slack
```

### 3. Recruiter Response Flow
```
Recruiter replies to DM
       │
       ▼
Manual update via Slack
       │
       ├─► /update-app [job_id] [response]
       │
       ▼
Slack Bot processes
       │
       ├─► Call API webhook
       │   └─► POST /webhook/recruiter-response
       │
       ▼
API Server
       │
       ├─► Update application status
       │   └─► Save response to DB
       │
       ▼
Database updated
       │
       ├─► Status: recruiter_replied
       │   └─► response_received_at: timestamp
       │       └─► recruiter_response: text
       │
       ▼
Stats automatically updated
       │
       ├─► /job-stats shows new reply count
```

## Component Descriptions

### Slack Bot (slack_bot.py)
**Responsibility:** User interface and command handling

- Handles all slash commands
- Presents interactive modals for user input
- Sends formatted messages to users
- Manages conversation context
- Logs all activities

**Technologies:** slack-bolt, asyncio

---

### Job Agent Core (job_agent_system.py)
**Responsibility:** Job matching and automation logic

**Components:**
1. **JobScraper** - Extracts job postings from multiple platforms
2. **JobMatcher** - Scores jobs against user profile (0-100)
3. **DMGenerator** - Creates personalized recruiter messages
4. **JobDatabase** - SQLite ORM for data persistence

**Technologies:** aiohttp, BeautifulSoup4, asyncio

---

### API Server (api_server.py)
**Responsibility:** RESTful interface and background job processing

- User profile management endpoints
- Job search trigger endpoint
- Application status tracking
- Statistics and analytics
- Background job queue management

**Technologies:** Flask, Python threading

---

### Database (SQLite)
**Responsibility:** Persistent data storage

**Tables:**
- `user_profiles` - User preferences and settings
- `jobs` - Job postings with match scores
- `applications` - Applications and DM status
- `slack_activity` - Audit trail

---

## Deployment Architecture

### Single Server (Development)
```
┌─────────────────────────────────┐
│     Docker Container            │
│  ┌───────────────────────────┐  │
│  │ Slack Bot (Port 3000)     │  │
│  ├───────────────────────────┤  │
│  │ API Server (Port 5000)    │  │
│  ├───────────────────────────┤  │
│  │ SQLite Database           │  │
│  └───────────────────────────┘  │
└─────────────────────────────────┘
     (docker-compose up)
```

### Multi-Server (Production)
```
┌────────────────┐
│ Load Balancer  │
│   (Nginx)      │
└────────┬───────┘
         │
    ┌────┴────┐
    │          │
┌───▼──────┐ ┌─▼────────┐
│ API #1   │ │ API #2   │
│ (Gunicorn)│ │(Gunicorn)│
└───┬──────┘ └─┬────────┘
    │          │
    └────┬─────┘
         │
┌────────▼────────┐
│  PostgreSQL     │
│  (Scalable DB)  │
└────────────────┘

Slack Bot: Separate ECS Task or Heroku Dyno
```

## Scaling Considerations

### Current Bottlenecks
1. **SQLite** - Single user/low concurrency (upgrade to PostgreSQL)
2. **Threading** - Background jobs use threads (upgrade to Celery + Redis)
3. **Web Scraping** - Sequential requests (use distributed crawlers)

### Optimization Path
```
Phase 1: SQLite → PostgreSQL
         Threading → Celery + Redis
         
Phase 2: Single scraper → Distributed scraper service
         
Phase 3: Add caching layer (Redis)
         Add CDN for static assets
         
Phase 4: Microservices (separate job scraper service)
         Event streaming (Kafka for real-time updates)
```

## Security Considerations

```
User Input
    ↓
[Input Validation] - Prevent SQL injection, XSS
    ↓
[Authentication] - Slack OAuth2
    ↓
[Authorization] - Users can only access own data
    ↓
[Rate Limiting] - Prevent abuse
    ↓
[Encryption] - TLS for API, encrypt sensitive data at rest
    ↓
[Audit Logging] - Track all actions
    ↓
Database
```

## Monitoring & Observability

```
┌──────────────────┐
│ Application Logs │ ──┐
├──────────────────┤   │
│ Error Tracking   │   ├──► Aggregation ──► Dashboard
├──────────────────┤   │                     (Datadog/ELK)
│ Metrics          │ ──┘
├──────────────────┤
│ Job Success Rate │
├──────────────────┤
│ API Response Time│
├──────────────────┤
│ DB Query Time    │
└──────────────────┘
```

## Integration Points

### External APIs
- **Slack API** - WebSocket events, HTTP REST
- **Indeed API** - REST (requires publisher ID)
- **LinkedIn API** - OAuth2 (requires approval)
- **Naukri API** - REST (rate limited)

### Optional Integrations
- **SendGrid** - Email notifications
- **AWS S3** - Resume/portfolio storage
- **Sentry** - Error tracking
- **Datadog** - Monitoring & APM
- **GitHub** - CI/CD pipelines

---

**Last Updated:** 2024
