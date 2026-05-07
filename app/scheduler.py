import logging

from apscheduler.schedulers.background import BackgroundScheduler
from sqlmodel import Session

from app.config import settings
from app.database import engine
from app.services.pipeline import run_full_pipeline

logger = logging.getLogger(__name__)
scheduler = BackgroundScheduler()

def _scheduled_fetch():
    with Session(engine) as session:
        results = run_full_pipeline(session)
        logger.info("Scheduled pipeline completed: %s", results)

def start_scheduler():
    scheduler.add_job(
        _scheduled_fetch,
        "interval",
        minutes=settings.fetch_interval_minutes,
        id="hourly_fetch",
        replace_existing=True,
    )
    scheduler.start()
    logger.info("Scheduler started (interval: %d min)", settings.fetch_interval_minutes)

def stop_scheduler():
    scheduler.shutdown()
