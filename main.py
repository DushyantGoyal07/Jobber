import os
import json
import warnings
import logging
import asyncio
import pandas as pd
from playwright.async_api import async_playwright
from datetime import datetime
from ai_matcher import AIMatcher
from platforms.naukri import NaukriScraper
from platforms.linkedin import LinkedInScraper

# Code starts from here -----------
warnings.filterwarnings("ignore")
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Load configuration and profile
with open('profile.json', 'r') as f:
    PROFILE = json.load(f)

TRACKER_FILE = 'tracker.csv'

def log_application(job_id, company_name, job_title, job_url, status, notes=""):
    """Logs the application attempt to the tracker CSV."""
    date_processed = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    df = pd.DataFrame([{
        'job_id': job_id,
        'company_name': company_name,
        'job_title': job_title,
        'job_url': job_url,
        'status': status,
        'date_processed': date_processed,
        'notes': notes
    }])
    df.to_csv(TRACKER_FILE, mode='a', header=not os.path.exists(TRACKER_FILE), index=False)
    logging.info(f"Logged: {company_name} - {job_title} -> {status}")

async def main():
    logging.info("Starting Auto Job Apply Bot...")
    
    # Check if tracker exists, if not create with headers
    if not os.path.exists(TRACKER_FILE):
        df = pd.DataFrame(columns=['job_id', 'company_name', 'job_title', 'job_url', 'status', 'date_processed', 'notes'])
        df.to_csv(TRACKER_FILE, index=False)

    ai = AIMatcher()

    async with async_playwright() as p:
        # Launch browser (set headless=False to see the action)
        browser = await p.chromium.launch(headless=False)
        
        # Setup context with saved state (cookies/storage) if available
        context_options = {}
        if os.path.exists("state.json"):
            context_options['storage_state'] = "state.json"
            
        context = await browser.new_context(**context_options)
        page = await context.new_page()

        logging.info("Initializing platform handlers...")
        naukri_bot = NaukriScraper(page, PROFILE)
        
        # Simulated discover step
        # jobs = await naukri_bot.discover_jobs("Python Developer", "Remote")
        
        # For demonstration purposes, mock a job application process:
        mock_jobs = [
            {"id": "j1", "company": "TechCorp", "title": "AI Engineer", "url": "https://naukri.com/job/1"}
        ]

        for job in mock_jobs:
            logging.info(f"\\n--- Processing Job: {job['title']} at {job['company']} ---")
            
            # 1. Extract JD
            jd_text = await naukri_bot.extract_job_description(job['url'])
            
            # 2. AI Evaluate
            score = ai.evaluate_fit(jd_text, json.dumps(PROFILE))
            logging.info(f"AI Match Score for {job['company']}: {score}/100")
            
            if score >= 70:  # Threshold
                # 3. Generate Cover Letter
                cl = ai.generate_cover_letter(jd_text, json.dumps(PROFILE), job['company'])
                logging.info(f"Generated Cover Letter: \\n{cl}\\n")
                
                # 4. Apply
                status = await naukri_bot.apply_to_job(job['url'], ai)
                
                # 5. Log tracking
                log_application(job['id'], job['company'], job['title'], job['url'], status)
            else:
                logging.info("Score too low, skipping application.")
                log_application(job['id'], job['company'], job['title'], job['url'], "skipped", f"Score: {score}")

            # Human-in-the-loop pause logic would go here
            await asyncio.sleep(2)

        # Save state after login to avoid logging in again
        await context.storage_state(path="state.json")
        await browser.close()
        logging.info("Bot finished execution.")

if __name__ == "__main__":
    asyncio.run(main())
