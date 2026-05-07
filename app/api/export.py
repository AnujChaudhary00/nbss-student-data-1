import json

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session

from app.database import get_session
from app.models.briefing import CarouselDraft
from app.services.carousel import export_carousel_images

router = APIRouter(prefix="/export", tags=["export"])

@router.post("/carousel/{carousel_id}")
def export_carousel(carousel_id: int, session: Session = Depends(get_session)):
    draft = session.get(CarouselDraft, carousel_id)
    if not draft:
        raise HTTPException(status_code=404, detail="Draft not found")
    slides = json.loads(draft.slides_json)
    output_dir = f"exports/carousel_{carousel_id}"
    paths = export_carousel_images(slides, output_dir, prefix=f"c{carousel_id}")
    draft.export_path = output_dir
    session.add(draft)
    session.commit()
    return {"exported_files": paths}
