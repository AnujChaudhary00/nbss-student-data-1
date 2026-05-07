from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from app.database import get_session
from app.models.source import NewsSource

router = APIRouter(prefix="/sources", tags=["sources"])

@router.get("/", response_model=list[NewsSource])
def list_sources(session: Session = Depends(get_session)):
    return session.exec(select(NewsSource)).all()

@router.post("/", response_model=NewsSource)
def create_source(source: NewsSource, session: Session = Depends(get_session)):
    session.add(source)
    session.commit()
    session.refresh(source)
    return source

@router.patch("/{source_id}/toggle", response_model=NewsSource)
def toggle_source(source_id: int, session: Session = Depends(get_session)):
    src = session.get(NewsSource, source_id)
    if not src:
        raise HTTPException(status_code=404, detail="Source not found")
    src.is_active = not src.is_active
    session.add(src)
    session.commit()
    session.refresh(src)
    return src

@router.delete("/{source_id}")
def delete_source(source_id: int, session: Session = Depends(get_session)):
    src = session.get(NewsSource, source_id)
    if not src:
        raise HTTPException(status_code=404, detail="Source not found")
    session.delete(src)
    session.commit()
    return {"ok": True}
