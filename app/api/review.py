from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlmodel import Session

from app.database import get_session
from app.models.briefing import Briefing
from app.models.story import Story

router = APIRouter(prefix="/review", tags=["review"])


class ApproveRequest(BaseModel):
    approved_by: str = "admin"


class StoryUpdate(BaseModel):
    neutral_headline: str | None = None
    summary: str | None = None
    why_it_matters: str | None = None


@router.patch("/briefings/{briefing_id}/approve")
def approve_briefing(
    briefing_id: int,
    body: ApproveRequest,
    session: Session = Depends(get_session),
):
    b = session.get(Briefing, briefing_id)
    if not b:
        raise HTTPException(status_code=404, detail="Briefing not found")
    b.status = "approved"
    b.approved_by = body.approved_by
    b.approved_at = datetime.now(UTC)
    session.add(b)
    session.commit()
    return {"status": "approved", "approved_by": b.approved_by, "approved_at": b.approved_at}


@router.patch("/briefings/{briefing_id}/reject")
def reject_briefing(
    briefing_id: int,
    reason: str = "",
    session: Session = Depends(get_session),
):
    b = session.get(Briefing, briefing_id)
    if not b:
        raise HTTPException(status_code=404, detail="Briefing not found")
    b.status = "rejected"
    b.rejection_reason = reason
    session.add(b)
    session.commit()
    return {"status": "rejected"}


@router.patch("/stories/{story_id}")
def edit_story(
    story_id: int,
    updates: StoryUpdate,
    session: Session = Depends(get_session),
):
    story = session.get(Story, story_id)
    if not story:
        raise HTTPException(status_code=404, detail="Story not found")
    for field, value in updates.model_dump(exclude_none=True).items():
        setattr(story, field, value)
    session.add(story)
    session.commit()
    session.refresh(story)
    return story
