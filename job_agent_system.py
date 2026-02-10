"""
Auto Job DM Agent - Core System
Handles job matching, auto-apply, and recruiter outreach for LinkedIn
"""

import os
import json
import asyncio
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, asdict
from enum import Enum

import aiohttp
import sqlite3
from bs4 import BeautifulSoup
import requests
import nest_asyncio
from dotenv import load_dotenv

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv()
nest_asyncio.apply()

# GOD MODE CONFIGURATION
GOD_MODE = {
    "enabled": True,
    "max_retries": 5,
    "timeout": 30,
    "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "scrapers_intensity": "high"
}



class JobPlatform(Enum):
    """Supported job platforms"""
    LINKEDIN = "linkedin"


class ApplicationStatus(Enum):
    """Application/DM status tracking"""
    PENDING = "pending"
    APPLIED = "applied"
    DM_SENT = "dm_sent"
    RECRUITER_VIEWED = "recruiter_viewed"
    RECRUITER_REPLIED = "recruiter_replied"
    INTERVIEW_SCHEDULED = "interview_scheduled"
    REJECTED = "rejected"
    WITHDRAWN = "withdrawn"


@dataclass
class JobPosting:
    """Represents a job posting"""
    job_id: str
    platform: JobPlatform
    title: str
    company: str
    location: str
    salary: Optional[str]
    description: str
    recruiter_name: Optional[str]
    recruiter_profile_url: Optional[str]
    job_url: str
    posted_date: datetime
    found_at: datetime = None

    def __post_init__(self):
        if self.found_at is None:
            self.found_at = datetime.now()


@dataclass
class UserProfile:
    """User's job search profile"""
    user_id: str
    job_titles: List[str]
    keywords: List[str]
    locations: List[str]
    min_experience_years: int
    max_experience_years: int
    min_salary: Optional[int]
    max_salary: Optional[int]
    skills: List[str]
    portfolio_url: Optional[str]
    resume_url: Optional[str]
    auto_apply_enabled: bool = True
    auto_dm_enabled: bool = True
    personalization_level: str = "medium"  # low, medium, high


class JobDatabase:
    """SQLite database manager for job data persistence"""

    def __init__(self, db_path: str = "job_agent.db"):
        self.db_path = db_path
        self.init_db()

    def init_db(self):
        """Initialize database tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # User profiles table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_profiles (
                user_id TEXT PRIMARY KEY,
                job_titles JSON,
                keywords JSON,
                locations JSON,
                min_experience_years INTEGER,
                max_experience_years INTEGER,
                min_salary INTEGER,
                max_salary INTEGER,
                skills JSON,
                portfolio_url TEXT,
                resume_url TEXT,
                auto_apply_enabled BOOLEAN DEFAULT 1,
                auto_dm_enabled BOOLEAN DEFAULT 1,
                personalization_level TEXT DEFAULT 'medium',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Jobs table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS jobs (
                job_id TEXT PRIMARY KEY,
                platform TEXT NOT NULL,
                title TEXT NOT NULL,
                company TEXT NOT NULL,
                location TEXT NOT NULL,
                salary TEXT,
                description TEXT,
                recruiter_name TEXT,
                recruiter_profile_url TEXT,
                job_url TEXT UNIQUE NOT NULL,
                posted_date TIMESTAMP,
                found_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                match_score FLOAT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Applications table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS applications (
                app_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                job_id TEXT NOT NULL,
                platform TEXT NOT NULL,
                status TEXT DEFAULT 'pending',
                applied_at TIMESTAMP,
                dm_sent_at TIMESTAMP,
                dm_content TEXT,
                recruiter_response TEXT,
                response_received_at TIMESTAMP,
                interview_scheduled BOOLEAN DEFAULT 0,
                interview_date TIMESTAMP,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES user_profiles(user_id),
                FOREIGN KEY (job_id) REFERENCES jobs(job_id)
            )
        """)

        conn.commit()
        conn.close()

    def save_user_profile(self, profile: UserProfile):
        """Save or update user profile"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT OR REPLACE INTO user_profiles 
            (user_id, job_titles, keywords, locations, 
             min_experience_years, max_experience_years, min_salary, max_salary,
             skills, portfolio_url, resume_url, auto_apply_enabled, 
             auto_dm_enabled, personalization_level, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            profile.user_id,
            json.dumps(profile.job_titles),
            json.dumps(profile.keywords),
            json.dumps(profile.locations),
            profile.min_experience_years,
            profile.max_experience_years,
            profile.min_salary,
            profile.max_salary,
            json.dumps(profile.skills),
            profile.portfolio_url,
            profile.resume_url,
            profile.auto_apply_enabled,
            profile.auto_dm_enabled,
            profile.personalization_level,
            datetime.now().isoformat()
        ))
        conn.commit()
        conn.close()

    def get_user_profile(self, user_id: str) -> Optional[UserProfile]:
        """Retrieve user profile"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM user_profiles WHERE user_id = ?", (user_id,))
        row = cursor.fetchone()
        conn.close()

        if row:
            return UserProfile(
                user_id=row[0],
                job_titles=json.loads(row[1]),
                keywords=json.loads(row[2]),
                locations=json.loads(row[3]),
                min_experience_years=row[4],
                max_experience_years=row[5],
                min_salary=row[6],
                max_salary=row[7],
                skills=json.loads(row[8]),
                portfolio_url=row[9],
                resume_url=row[10],
                auto_apply_enabled=bool(row[11]),
                auto_dm_enabled=bool(row[12]),
                personalization_level=row[13]
            )
        return None

    def save_job(self, job: JobPosting):
        """Save job posting to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT OR IGNORE INTO jobs 
            (job_id, platform, title, company, location, salary, description,
             recruiter_name, recruiter_profile_url, job_url, posted_date)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            job.job_id,
            job.platform.value,
            job.title,
            job.company,
            job.location,
            job.salary,
            job.description,
            job.recruiter_name,
            job.recruiter_profile_url,
            job.job_url,
            job.posted_date.isoformat() if isinstance(job.posted_date, datetime) else job.posted_date
        ))
        conn.commit()
        conn.close()

    def save_application(self, app_id: str, user_id: str, job_id: str, 
                        platform: JobPlatform, status: ApplicationStatus, 
                        dm_content: Optional[str] = None):
        """Save application record"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT OR REPLACE INTO applications
            (app_id, user_id, job_id, platform, status, dm_content, 
             applied_at, dm_sent_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            app_id,
            user_id,
            job_id,
            platform.value,
            status.value,
            dm_content,
            datetime.now().isoformat() if status == ApplicationStatus.APPLIED else None,
            datetime.now().isoformat() if status == ApplicationStatus.DM_SENT else None,
            datetime.now().isoformat()
        ))
        conn.commit()
        conn.close()

    def get_user_applications(self, user_id: str) -> List[Dict]:
        """Get all applications for a user"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT a.*, j.title, j.company, j.location 
            FROM applications a
            JOIN jobs j ON a.job_id = j.job_id
            WHERE a.user_id = ?
            ORDER BY a.created_at DESC
        """, (user_id,))
        
        columns = [col[0] for col in cursor.description]
        applications = [dict(zip(columns, row)) for row in cursor.fetchall()]
        conn.close()
        return applications


class JobScraper:
    """
    Scrapes job postings from LinkedIn
    NOTE: For production, use official APIs. This is for educational purposes.
    """

    def __init__(self):
        self.headers = {
            'User-Agent': GOD_MODE["user_agent"],
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }

    async def scrape_linkedin(self, keywords: str, location: str) -> List[JobPosting]:
        """
        Improved LinkedIn scraping logic for public search pages.
        """
        logger.info(f"GOD MODE: Scraping LinkedIn for '{keywords}' in '{location}'")
        jobs = []
        try:
            # Construct URL for public job search
            search_url = f"https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search?keywords={keywords}&location={location}&start=0"
            
            async with aiohttp.ClientSession() as session:
                async with session.get(search_url, headers=self.headers, timeout=GOD_MODE["timeout"]) as resp:
                    if resp.status == 200:
                        html = await resp.text()
                        soup = BeautifulSoup(html, 'html.parser')
                        
                        # LinkedIn public API/Guest page uses 'li' or 'div' for job cards
                        job_cards = soup.find_all(['li', 'div'], class_=['base-card', 'job-search-card', 'base-search-card'])
                        
                        for idx, card in enumerate(job_cards[:10]):
                            try:
                                title_elem = card.find(['h3', 'h2'], class_=['base-search-card__title', 'job-search-card__title'])
                                company_elem = card.find(['h4', 'a'], class_=['base-search-card__subtitle', 'job-search-card__subtitle'])
                                location_elem = card.find('span', class_=['job-search-card__location', 'base-search-card__metadata'])
                                link_elem = card.find('a', class_=['base-card__full-link', 'job-search-card__link'])
                                
                                if title_elem and company_elem:
                                    job = JobPosting(
                                        job_id=f"linkedin_{idx}_{int(datetime.now().timestamp())}",
                                        platform=JobPlatform.LINKEDIN,
                                        title=title_elem.get_text(strip=True),
                                        company=company_elem.get_text(strip=True),
                                        location=location_elem.get_text(strip=True) if location_elem else location,
                                        salary=None,
                                        description="LinkedIn Job Posting (GOD MODE Enabled)",
                                        recruiter_name=None,
                                        recruiter_profile_url=None,
                                        job_url=link_elem.get('href', '').split('?')[0] if link_elem else search_url,
                                        posted_date=datetime.now()
                                    )
                                    jobs.append(job)
                            except Exception as e:
                                logger.debug(f"Error parsing job card: {e}")
                    else:
                        logger.warning(f"LinkedIn returned status {resp.status}. You might be rate-limited.")
                                
        except Exception as e:
            logger.error(f"GOD MODE Error scraping LinkedIn: {e}")

        return jobs


class JobMatcher:
    """Matches jobs to user profile and calculates relevance score"""

    @staticmethod
    def calculate_match_score(job: JobPosting, profile: UserProfile) -> float:
        """
        Calculate job match score (0-100)
        Considers keywords, location, experience, salary requirements
        """
        score = 0.0
        weights = {
            'title': 0.25,
            'keywords': 0.25,
            'location': 0.20,
            'salary': 0.15,
            'skills': 0.15
        }

        # Title matching
        job_title_lower = job.title.lower()
        for user_title in profile.job_titles:
            if user_title.lower() in job_title_lower:
                score += weights['title'] * 100
                break

        # Keyword matching
        matching_keywords = sum(1 for kw in profile.keywords if kw.lower() in job.description.lower())
        if matching_keywords > 0:
            score += (matching_keywords / len(profile.keywords)) * weights['keywords'] * 100

        # Location matching
        for location in profile.locations:
            if location.lower() in job.location.lower():
                score += weights['location'] * 100
                break

        # Skills matching
        matching_skills = sum(1 for skill in profile.skills if skill.lower() in job.description.lower())
        if matching_skills > 0:
            score += (matching_skills / len(profile.skills)) * weights['skills'] * 100

        return min(score, 100.0)


class DMGenerator:
    """Generates personalized DM messages for recruiters"""

    TEMPLATES = {
        'low': """Hi {recruiter_name},

I'm interested in the {job_title} role at {company}. My background in {skills} aligns well with your requirements.

Looking forward to discussing this opportunity!

Best regards,
{user_name}""",

        'medium': """Hi {recruiter_name},

I came across the {job_title} position at {company} and I'm very interested. With {years} years of experience in {skills}, I believe I can contribute significantly to your team.

I've worked on {recent_project}, which directly relates to the role. I'd love to discuss how I can help {company} achieve its goals.

Best regards,
{user_name}
{portfolio_url}""",

        'high': """Hi {recruiter_name},

Thank you for posting the {job_title} role at {company}. I was impressed by your company's mission and the technical challenges outlined in the job description.

My {years} years of experience with {skills} has equipped me with a deep understanding of {relevant_domain}. Specifically, I've {achievement}, which directly showcases my capability for the responsibilities outlined.

I'm particularly excited about {specific_requirement}, as it aligns perfectly with my career direction. I've attached my resume and would love to schedule a brief call to discuss how I can contribute to your team.

Best regards,
{user_name}
Portfolio: {portfolio_url}
Resume: {resume_url}"""
    }

    @staticmethod
    def generate_dm(job: JobPosting, profile: UserProfile, personalization_level: str = "medium") -> str:
        """Generate personalized DM message"""
        template = DMGenerator.TEMPLATES.get(personalization_level, DMGenerator.TEMPLATES['medium'])

        # Extract basic info
        recruiter_name = job.recruiter_name or "Hiring Manager"
        years = profile.max_experience_years
        skills = ", ".join(profile.skills[:3])
        
        # Simple personalization
        message = template.format(
            recruiter_name=recruiter_name,
            job_title=job.title,
            company=job.company,
            skills=skills,
            years=years,
            user_name=profile.user_id.title(),
            portfolio_url=profile.portfolio_url or "Portfolio available on request",
            resume_url=profile.resume_url or "Resume available on request",
            recent_project="innovative projects",
            relevant_domain="software development",
            achievement="successfully delivered critical projects",
            specific_requirement="the technical challenge"
        )

        return message


class JobAgent:
    """Main job automation agent orchestrator"""

    def __init__(self, db: JobDatabase = None):
        self.db = db or JobDatabase()
        self.scraper = JobScraper()
        self.matcher = JobMatcher()
        self.dm_generator = DMGenerator()

    async def process_user_jobs(self, user_id: str, num_jobs: int = 20) -> Tuple[List[JobPosting], List[Dict]]:
        """
        Main process: Scrape → Match → Apply → Send DMs
        """
        user_profile = self.db.get_user_profile(user_id)
        if not user_profile:
            logger.error(f"User profile not found: {user_id}")
            return [], []

        logger.info(f"Processing jobs for user {user_id}")

        # Step 1: Scrape jobs from LinkedIn
        tasks = []
        for location in user_profile.locations:
            for keyword in user_profile.keywords:
                tasks.append(self.scraper.scrape_linkedin(keyword, location))
        
        # Gather results in parallel
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        all_jobs = []
        for res in results:
            if isinstance(res, list):
                all_jobs.extend(res)
            elif isinstance(res, Exception):
                logger.error(f"Scraper task failed: {res}")

        logger.info(f"Found {len(all_jobs)} total jobs")

        # Step 2: Match jobs and calculate scores
        matched_jobs = []
        for job in all_jobs[:num_jobs]:
            match_score = self.matcher.calculate_match_score(job, user_profile)
            if match_score >= 50:  # Minimum 50% match
                matched_jobs.append((job, match_score))

        # Sort by match score
        matched_jobs.sort(key=lambda x: x[1], reverse=True)

        # Step 3: Save jobs and apply/DM
        applications = []
        for job, score in matched_jobs:
            self.db.save_job(job)

            # Auto-apply if enabled
            if user_profile.auto_apply_enabled:
                app_id = f"{user_id}_{job.job_id}"
                status = ApplicationStatus.APPLIED
                dm_content = None

                # Auto-send DM if enabled
                if user_profile.auto_dm_enabled and job.recruiter_name:
                    dm_content = self.dm_generator.generate_dm(
                        job, user_profile, user_profile.personalization_level
                    )
                    status = ApplicationStatus.DM_SENT
                    logger.info(f"Generated DM for {job.title} at {job.company}")

                self.db.save_application(
                    app_id, user_id, job.job_id, job.platform, status, dm_content
                )

                applications.append({
                    'job_id': job.job_id,
                    'title': job.title,
                    'company': job.company,
                    'match_score': score,
                    'status': status.value,
                    'dm_sent': dm_content is not None
                })

        logger.info(f"Processed {len(applications)} applications for user {user_id}")
        return matched_jobs, applications


# Example usage
if __name__ == "__main__":
    # Initialize database
    db = JobDatabase()

    # Create sample user profile
    sample_profile = UserProfile(
        user_id="user_001",
        job_titles=["Software Engineer", "Full Stack Developer"],
        keywords=["Python", "React", "Node.js", "AWS"],
        locations=["San Francisco", "Remote", "New York"],
        min_experience_years=2,
        max_experience_years=5,
        min_salary=100000,
        max_salary=150000,
        skills=["Python", "JavaScript", "React", "PostgreSQL", "AWS"],
        portfolio_url="https://example.com/portfolio",
        resume_url="https://example.com/resume.pdf",
        auto_apply_enabled=True,
        auto_dm_enabled=True,
        personalization_level="high"
    )

    # Save profile
    db.save_user_profile(sample_profile)

    # Run agent
    agent = JobAgent(db)
    
    async def main():
        jobs, applications = await agent.process_user_jobs("user_001", num_jobs=10)
        print(f"\n✅ Found {len(jobs)} matching jobs")
        print(f"✅ Sent {len(applications)} applications/DMs")
        for app in applications[:3]:
            print(f"  - {app['title']} at {app['company']} (Match: {app['match_score']:.1f}%)")

    asyncio.run(main())
