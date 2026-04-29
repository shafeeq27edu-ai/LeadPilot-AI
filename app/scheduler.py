import time
import schedule
import logging
from app.main import run_pipeline, validate_env

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def job():
    logger.info("Starting scheduled LeadPilot pipeline...")
    # You can configure the niche and location through environment variables or hardcode them here
    # for the daily run.
    niche = "restaurants"
    location = "Bangalore"
    limit = 50
    dry_run = False
    
    try:
        run_pipeline(niche, location, limit, dry_run)
    except Exception as e:
        logger.error(f"Scheduled pipeline run failed: {e}")

if __name__ == "__main__":
    logger.info("Initializing LeadPilot Scheduler...")
    validate_env()
    
    # Schedule the job every day at 9:00 AM
    schedule.every().day.at("09:00").do(job)
    
    logger.info("Scheduler is running. Waiting for next scheduled run...")
    
    while True:
        schedule.run_pending()
        time.sleep(60) # Wait one minute before checking again
