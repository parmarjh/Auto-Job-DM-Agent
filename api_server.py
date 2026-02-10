"""
Flask API Server for Job Agent
Handles webhooks, background jobs, and API endpoints
"""

import os
import json
import asyncio
import logging
from datetime import datetime, timedelta
from flask import Flask, request, jsonify
from threading import Thread
import uuid
from typing import Optional
import nest_asyncio

# Apply nest_asyncio to allow nested event loops (useful for background jobs)
nest_asyncio.apply()

from job_agent_system import JobAgent, JobDatabase, UserProfile

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
db = JobDatabase()
agent = JobAgent(db)

# In-memory job queue (in production, use Celery + Redis)
job_queue = {}


# ========== API ENDPOINTS ==========

@app.route("/", methods=["GET"])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "Job Agent API",
        "timestamp": datetime.now().isoformat()
    })


@app.route("/api/v1/user", methods=["POST"])
def create_user():
    """Create or update user profile"""
    try:
        data = request.json
        
        # Validate required fields
        required = ["user_id", "job_titles", "keywords", "locations"]
        if not all(field in data for field in required):
            return jsonify({"error": "Missing required fields"}), 400
        
        # Parse experience
        exp_parts = str(data.get("experience", "2-5")).split("-")
        min_exp = int(exp_parts[0].strip())
        max_exp = int(exp_parts[1].strip()) if len(exp_parts) > 1 else min_exp
        
        # Parse salary
        salary_parts = str(data.get("salary_range", "100000-150000")).split("-")
        min_salary = int(salary_parts[0]) if salary_parts[0] else None
        max_salary = int(salary_parts[1]) if len(salary_parts) > 1 else min_salary
        
        # Create profile
        profile = UserProfile(
            user_id=data["user_id"],
            job_titles=data["job_titles"],
            keywords=data["keywords"],
            locations=data["locations"],
            min_experience_years=min_exp,
            max_experience_years=max_exp,
            min_salary=min_salary,
            max_salary=max_salary,
            skills=data.get("skills", []),
            portfolio_url=data.get("portfolio_url"),
            resume_url=data.get("resume_url"),
            auto_apply_enabled=data.get("auto_apply_enabled", True),
            auto_dm_enabled=data.get("auto_dm_enabled", True),
            personalization_level=data.get("personalization_level", "medium")
        )
        
        # Save profile
        db.save_user_profile(profile)
        
        return jsonify({
            "success": True,
            "user_id": profile.user_id,
            "message": "Profile created successfully"
        }), 201
        
    except Exception as e:
        logger.error(f"Error creating user: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/api/v1/user/<user_id>", methods=["GET"])
def get_user(user_id):
    """Get user profile"""
    try:
        profile = db.get_user_profile(user_id)
        if not profile:
            return jsonify({"error": "User not found"}), 404
        
        return jsonify({
            "user_id": profile.user_id,
            "job_titles": profile.job_titles,
            "keywords": profile.keywords,
            "locations": profile.locations,
            "min_experience_years": profile.min_experience_years,
            "max_experience_years": profile.max_experience_years,
            "min_salary": profile.min_salary,
            "max_salary": profile.max_salary,
            "skills": profile.skills,
            "portfolio_url": profile.portfolio_url,
            "resume_url": profile.resume_url,
            "auto_apply_enabled": profile.auto_apply_enabled,
            "auto_dm_enabled": profile.auto_dm_enabled,
            "personalization_level": profile.personalization_level
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting user: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/api/v1/user/<user_id>", methods=["PUT"])
def update_user(user_id):
    """Update user profile"""
    try:
        profile = db.get_user_profile(user_id)
        if not profile:
            return jsonify({"error": "User not found"}), 404
        
        data = request.json
        
        # Update fields
        if "job_titles" in data:
            profile.job_titles = data["job_titles"]
        if "keywords" in data:
            profile.keywords = data["keywords"]
        if "locations" in data:
            profile.locations = data["locations"]
        if "auto_apply_enabled" in data:
            profile.auto_apply_enabled = data["auto_apply_enabled"]
        if "auto_dm_enabled" in data:
            profile.auto_dm_enabled = data["auto_dm_enabled"]
        if "personalization_level" in data:
            profile.personalization_level = data["personalization_level"]
        
        # Save
        db.save_user_profile(profile)
        
        return jsonify({"success": True, "message": "Profile updated"}), 200
        
    except Exception as e:
        logger.error(f"Error updating user: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/api/v1/jobs/search", methods=["POST"])
def search_and_apply():
    """Trigger job search and apply"""
    try:
        data = request.json
        user_id = data.get("user_id")
        num_jobs = data.get("num_jobs", 20)
        
        if not user_id:
            return jsonify({"error": "user_id required"}), 400
        
        # Check if user exists
        profile = db.get_user_profile(user_id)
        if not profile:
            return jsonify({"error": "User not found"}), 404
        
        # Create job queue entry
        job_id = str(uuid.uuid4())
        job_queue[job_id] = {
            "status": "in_progress",
            "user_id": user_id,
            "start_time": datetime.now().isoformat(),
            "applications_count": 0
        }
        
        # Run in background thread
        def run_search():
            try:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                matched_jobs, applications = loop.run_until_complete(
                    agent.process_user_jobs(user_id, num_jobs)
                )
                loop.close()
                
                job_queue[job_id]["status"] = "completed"
                job_queue[job_id]["applications_count"] = len(applications)
                job_queue[job_id]["end_time"] = datetime.now().isoformat()
                
            except Exception as e:
                logger.error(f"Error in background job: {e}")
                job_queue[job_id]["status"] = "failed"
                job_queue[job_id]["error"] = str(e)
        
        thread = Thread(target=run_search, daemon=True)
        thread.start()
        
        return jsonify({
            "success": True,
            "job_id": job_id,
            "status": "queued",
            "message": "Job search started in background"
        }), 202
        
    except Exception as e:
        logger.error(f"Error starting job search: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/api/v1/jobs/status/<job_id>", methods=["GET"])
def get_job_status(job_id):
    """Check background job status"""
    if job_id not in job_queue:
        return jsonify({"error": "Job not found"}), 404
    
    return jsonify(job_queue[job_id]), 200


@app.route("/api/v1/applications/<user_id>", methods=["GET"])
def get_applications(user_id):
    """Get user's applications"""
    try:
        applications = db.get_user_applications(user_id)
        
        # Group by status
        by_status = {}
        for app in applications:
            status = app['status']
            if status not in by_status:
                by_status[status] = []
            by_status[status].append(app)
        
        return jsonify({
            "total": len(applications),
            "by_status": {
                status: len(apps) for status, apps in by_status.items()
            },
            "applications": applications
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting applications: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/api/v1/webhook/recruiter-response", methods=["POST"])
def webhook_recruiter_response():
    """
    Webhook to update application when recruiter responds
    In production, this would be called by Slack when user updates DM status
    """
    try:
        data = request.json
        app_id = data.get("app_id")
        response_text = data.get("response_text")
        
        if not app_id:
            return jsonify({"error": "app_id required"}), 400
        
        # Update in database
        conn = __import__('sqlite3').connect("job_agent.db")
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE applications 
            SET status = 'recruiter_replied', 
                recruiter_response = ?, 
                response_received_at = ?
            WHERE app_id = ?
        """, (response_text, datetime.now().isoformat(), app_id))
        conn.commit()
        conn.close()
        
        return jsonify({"success": True, "message": "Response recorded"}), 200
        
    except Exception as e:
        logger.error(f"Error in webhook: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/api/v1/webhook/interview-scheduled", methods=["POST"])
def webhook_interview_scheduled():
    """Webhook to mark interview scheduled"""
    try:
        data = request.json
        app_id = data.get("app_id")
        interview_date = data.get("interview_date")
        
        if not app_id:
            return jsonify({"error": "app_id required"}), 400
        
        # Update in database
        conn = __import__('sqlite3').connect("job_agent.db")
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE applications 
            SET status = 'interview_scheduled', 
                interview_scheduled = 1,
                interview_date = ?
            WHERE app_id = ?
        """, (interview_date, app_id))
        conn.commit()
        conn.close()
        
        return jsonify({"success": True, "message": "Interview scheduled"}), 200
        
    except Exception as e:
        logger.error(f"Error in webhook: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/api/v1/stats/<user_id>", methods=["GET"])
def get_stats(user_id):
    """Get user statistics"""
    try:
        applications = db.get_user_applications(user_id)
        
        if not applications:
            return jsonify({
                "total_applications": 0,
                "dms_sent": 0,
                "recruiter_replies": 0,
                "interviews_scheduled": 0
            }), 200
        
        total = len(applications)
        dms_sent = len([a for a in applications if a['status'] in ['dm_sent', 'recruiter_replied', 'interview_scheduled']])
        replies = len([a for a in applications if a['status'] == 'recruiter_replied'])
        interviews = len([a for a in applications if a['status'] == 'interview_scheduled'])
        
        return jsonify({
            "total_applications": total,
            "dms_sent": dms_sent,
            "recruiter_replies": replies,
            "interviews_scheduled": interviews,
            "reply_rate_percent": (replies / dms_sent * 100) if dms_sent > 0 else 0
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        return jsonify({"error": str(e)}), 500


@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint not found"}), 404


@app.errorhandler(500)
def server_error(error):
    return jsonify({"error": "Internal server error"}), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
