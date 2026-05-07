import logging

from fastapi import APIRouter, BackgroundTasks, Depends
from sqlmodel import Session, select

from app.database import engine, get_session
from app.models.briefing import Briefing

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/briefings", tags=["briefings"])


def _run_pipeline_in_background() -> None:
    from app.services.pipeline import run_full_pipeline
    with Session(engine) as session:
        results = run_full_pipeline(session)
        logger.info("Manual pipeline completed: %s", results)


@router.get("/", response_model=list[Briefing])
def list_briefings(session: Session = Depends(get_session)):
    return session.exec(select(Briefing).order_by(Briefing.run_at.desc())).all()


@router.post("/fetch")
def trigger_fetch(background_tasks: BackgroundTasks):
    background_tasks.add_task(_run_pipeline_in_background)
    return {"message": "Fetch job queued"}
