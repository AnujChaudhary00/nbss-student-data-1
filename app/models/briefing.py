from datetime import datetime

from sqlmodel import Field, SQLModel


class Briefing(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    run_at: datetime = Field(default_factory=datetime.utcnow)
    story_ids_json: str = ""        # JSON list of story IDs
    status: str = "draft"           # draft | approved | rejected | exported
    approved_by: str | None = None
    approved_at: datetime | None = None
    rejection_reason: str | None = None

class CarouselDraft(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    briefing_id: int = Field(foreign_key="briefing.id")
    story_id: int = Field(foreign_key="story.id")
    cover_slide: str = ""
    slides_json: str = ""           # JSON list of slide dicts
    caption: str = ""
    hashtags: str = ""
    export_path: str | None = None
    wp_draft_id: int | None = None
