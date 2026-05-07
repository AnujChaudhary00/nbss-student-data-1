from datetime import datetime

from sqlmodel import Field, SQLModel


class Article(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    source_id: int = Field(foreign_key="newssource.id")
    title: str
    url: str
    content: str | None = None
    published_at: datetime | None = None
    fetched_at: datetime = Field(default_factory=datetime.utcnow)
    category: str
    content_hash: str = ""          # for deduplication
    story_group_id: int | None = None
